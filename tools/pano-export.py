"""从带余量的 Cycles 帧生成 2:1 等距柱状 JPEG 和选景缩略图。写入 GPano，不写入经纬度。"""
import subprocess as sp,sys,json,struct,math
from pathlib import Path
from hashlib import sha256
from io import BytesIO
from xml.etree import ElementTree as ET
import numpy as np
from PIL import Image
from html import escape
Image.MAX_IMAGE_PIXELS=110000000
root=Path(__file__).resolve().parents[1]
args=sys.argv[1:]
folder=root/'data/qa/panorama'
draft='draft' in args
out=folder/('test' if draft else 'exports')
out.mkdir(parents=True,exist_ok=True)
positions=json.loads((root/'art/cinema/panoramas.json').read_text())
names=set(args)-{'draft','replace'}
assert not names-set(c['id'] for c in positions)
def stamp(buf,c,w):
    assert buf[:2]==b'\xff\xd8'
    heading=c['poses'][0][1]%360
    pitch=c['poses'][0][2];vf=c['poses'][0][3]
    attrs=dict(UsePanoramaViewer='True',ProjectionType='equirectangular',
        CaptureSoftware='Blender Cycles',StitchingSoftware='Shangyuan',SourcePhotosCount=1,
        FullPanoWidthPixels=w,FullPanoHeightPixels=w//2,
        CroppedAreaImageWidthPixels=w,CroppedAreaImageHeightPixels=w//2,
        CroppedAreaLeftPixels=0,CroppedAreaTopPixels=0,PoseHeadingDegrees=0,
        InitialViewHeadingDegrees=round(heading,2),InitialViewPitchDegrees=pitch,
        InitialViewRollDegrees=0,InitialVerticalFOVDegrees=vf)
    fields=' '.join('GPano:'+k+'="'+escape(str(v))+'"' for k,v in attrs.items())
    xml=f'''<x:xmpmeta xmlns:x="adobe:ns:meta/"><rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#"><rdf:Description rdf:about="" xmlns:GPano="http://ns.google.com/photos/1.0/panorama/" xmlns:dc="http://purl.org/dc/elements/1.1/" {fields}><dc:title><rdf:Alt><rdf:li xml:lang="x-default">上元灯录 · {escape(c['name'])}</rdf:li></rdf:Alt></dc:title></rdf:Description></rdf:RDF></x:xmpmeta>'''.encode()
    ET.fromstring(xml)
    payload=b'http://ns.adobe.com/xap/1.0/\0'+xml
    # APP0 JFIF 在前，XMP 紧随其后。
    j=4+int.from_bytes(buf[4:6],'big') if buf[2:4]==b'\xff\xe0' else 2
    return buf[:j]+b'\xff\xe1'+struct.pack('>H',len(payload)+2)+payload+buf[j:]
def fingerprint(data):return sha256(data).hexdigest()
def render(src,filters,q):
    return sp.check_output(['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-threads','3','-filter_threads','3','-i',str(src),'-vf',filters,
        '-map_metadata','-1','-frames:v','1','-an','-pix_fmt','yuvj444p','-c:v','mjpeg','-q:v',str(q),'-threads','3','-f','image2pipe','pipe:1'])
def check(buf,w,h,spherical):
    with Image.open(BytesIO(buf)) as im:
        assert im.size==(w,h) and im.format=='JPEG' and im.mode=='RGB'
        im.load()
        data={'width':w,'height':h,'size':len(buf),'sha256':fingerprint(buf)}
        if spherical:
            assert f'GPano:FullPanoWidthPixels="{w}"'.encode() in buf[:2400]
            assert b'GPano:ProjectionType="equirectangular"' in buf[:2400]
            margin=np.int16(np.concatenate((np.asarray(im.crop((w-16,0,w,h))),np.asarray(im.crop((0,0,16,h)))),axis=1))
            delta=np.mean(abs(np.diff(margin,axis=1)),axis=2)
            boundary=delta[:,15];ref=np.delete(delta,15,axis=1)
            data.update(seam=round(float(boundary.mean()),3),other=round(float(ref.mean()),3),p99=round(float(np.quantile(boundary,.99)),3))
            assert data['seam']<max(6.4,3*data['other']),data
        else:
            assert np.asarray(im).std()>17
        return data
def build(scene):
    key=scene['id']
    src=next((p for k in (['closer','lighting','sketch'] if draft else ['render']) if (p:=folder/k/(key+'.png')).is_file()),None)
    if not src:raise FileNotFoundError(key)
    meta=json.loads(src.with_suffix('.json').read_text())
    assert meta['id']==key and meta['project']==scene['scene'] and meta['sha256']==fingerprint(src.read_bytes())
    width=meta['width'];guard=meta['guard']
    if not draft:
        assert width==12288 and meta['samples']>=96
        assert meta['base']==fingerprint((root/'delivery'/(meta['project']+'.blend')).read_bytes())
    with Image.open(src) as im:
        assert im.size==(width+2*guard,width//2)
        im.verify()
    poses=scene['poses'];cam=poses[0]
    checks=out/(key+'.json')
    files={}
    known={}
    if checks.is_file():
        prev=json.loads(checks.read_text())
        if prev.get('source')==meta and prev.get('scene')==scene:known=prev['files']
    def save(tag,w,h,filters,q,spherical):
        dst=out/(key+'-'+tag+'.jpg')
        if dst.is_file() and tag in known and 'replace' not in args and fingerprint(dst.read_bytes())==known[tag]['sha256']:
            files[tag]=known[tag];return
        crop=f'crop={width}:{width//2}:{guard}:0'
        buf=render(src,crop+','+filters,q)
        if spherical:buf=stamp(buf,scene,w)
        info=check(buf,w,h,spherical)
        dst.write_bytes(buf)
        files[tag]=info
        print(key,tag,w,h,len(buf),'join',info.get('seam',''),info.get('other',''),flush=True)
    for tag,w,q in [('full',width,2),('mini',width//2,3),('low',768 if draft else 3072,4)]:
        save(tag,w,w//2,f'scale={w}:{w//2}:out_range=full:flags=lanczos+accurate_rnd+full_chroma_int',q,True)
    for tag,w,h in [('thumb',416,234),('poster',1200,675)]:
        _,yaw,pitch,vf,*_=cam
        hf=math.degrees(math.atan(math.tan(math.radians(vf/2))*w/h))*2
        save(tag,w,h,f'v360=e:flat:yaw={yaw}:pitch={pitch}:h_fov={hf}:v_fov={vf}:w={w}:h={h}:interp=lanczos,scale={w}:{h}:out_range=full',2,False)
    if key=='street':
        w,h=1440,600
        yaw=cam[1];pitch=19.7 if key=='street' else 26
        hf=99.8 if key=='street' else 118
        vf=math.degrees(math.atan(math.tan(math.radians(hf/2))*h/w))*2
        save('cover',w,h,f'v360=e:flat:yaw={yaw}:pitch={pitch}:h_fov={hf}:v_fov={vf}:w={w}:h={h}:interp=lanczos,scale={w}:{h}:out_range=full',2,False)
    checks.write_text(json.dumps(dict(source=meta,scene=scene,files=files),ensure_ascii=False,indent=2)+'\n')
for scene in positions:
    if not names or scene['id'] in names:build(scene)

