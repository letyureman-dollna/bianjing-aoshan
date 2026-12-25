"""核验 Cycles 竖幅和中央交叠区。图像只由 FFmpeg 编码，Python 逐带比对实际样值。"""
import sys,json,subprocess as sp
from pathlib import Path
import numpy as np
from portrait_panels import is_master,digest,retain,record,rectangles
ROOT=Path(__file__).resolve().parents[1]
test='proof' in sys.argv
source=ROOT/'data/qa/portrait'/('proof' if test else 'final')
target=source if test else ROOT/'delivery/附录/大画幅'
report=source/'checks.json' if test else ROOT/'data/qa/validation/portraits.json'
def info(p):
    data=json.loads(sp.check_output(['ffprobe','-loglevel','error','-show_entries','stream=pix_fmt,width,height,color_range,bits_per_raw_sample,color_transfer,color_primaries','-of','json',str(p)]))
    return data['streams'][0]
def pixels(path,w,h):
    buf=sp.check_output(['ffmpeg','-nostdin','-v','error','-xerror','-threads','2','-filter_threads','2',
        '-i',str(path),'-frames:v','1','-pix_fmt','rgb48le','-f','rawvideo','-'])
    return np.frombuffer(buf,dtype='<u2').reshape(h,w,3)
def stats(v):
    return {name:round(float(value),4) for name,value in [('mean',v.mean()),('maximum',v.max()),('p95',np.quantile(v,.95))]}
def seam(a,pos):
    region=a[pos-9:pos+9].astype('int32')
    lines=np.abs(np.diff(region,axis=0)).mean(axis=(1,2))/257.
    s=float(lines[8])
    return dict(center=round(s,4),neighbours=round(float(np.median(lines)),4),ratio=round(float(s/max(.01,np.median(lines))),3))
def inspect(city):
    folder=source/city
    log=json.loads((folder/'master.json').read_text())
    p=log['plan'];w=p['width'];h=p['height'];pad=p['pad'];edge=p['edge']
    main=target/log['file']
    dim=info(main)
    print('校验',main.name,w,h,flush=True)
    assert is_master(main,w,h) and dim['pix_fmt']=='rgb48be' and p['depth']==16 and w*5==h*4
    assert log['sha256']==digest(main)
    assert len(log['panels'])==4 and (test or (w==6144 and h==7680 and p['samples']>=112))
    deps=[ROOT/'tools'/k for k in p['files'] if k.endswith('.py')]
    deps+=[ROOT/f'delivery/{city}.blend']
    if city=='song':deps.append(ROOT/'art/library/御街手灯.glb')
    assert p['files']=={d.name:digest(d) for d in deps}
    image=pixels(main,w,h)
    small=image[::5,::5]
    values=len(np.unique(small))
    assert values>4096 and small.std()>3100
    low=(small%257==0).mean()
    assert low<.2
    def raw(idx):
        item=folder/(str(idx+1)+'.png')
        row=log['panels'][idx]
        rect=row['plan']['rectangle']
        assert row['sha256']==digest(item)
        assert rect==rectangles(w,h,pad)[idx]
        assert is_master(item,rect['width'],rect['height'])
        return pixels(item,rect['width'],rect['height'])
    # 只换算为 8 位计数单位来读误差。主图和四个分幅仍以 16 位逐点比对。
    direct=0
    for k in range(4):
        r=raw(k)
        x0=0 if k%2==0 else pad+edge
        y0=0 if k//2==0 else pad+edge
        x=0 if k%2==0 else w//2+edge
        y=0 if k//2==0 else h//2+edge
        rw=w//2-edge;rh=h//2-edge
        assert np.array_equal(r[y0:y0+rh,x0:x0+rw],image[y:y+rh,x:x+rw])
        direct+=rw*rh
        del r
    # 比对交叠带两端和中部。相机视角一致时，误差主要来自降噪和有限半径的辉光。
    bands=[]
    for first,other,vertical in ((0,1,False),(2,3,False),(0,2,True),(1,3,True)):
        left=raw(first);right=raw(other)
        if not vertical:left=left.transpose(1,0,2);right=right.transpose(1,0,2)
        center=(h if vertical else w)//2
        zone1=left[center-edge:center+edge]
        zone2=right[pad-edge:pad+edge]
        err=np.abs(zone1.astype('int32')-zone2)/257
        bands.append(stats(err))
        del left,right,zone1,zone2,err
    protect=seam(image,h//2),seam(image.transpose(1,0,2),w//2)
    print('交叠带',bands,'中线',protect,flush=True)
    assert all(q['mean']<12. and q['p95']<44 for q in bands)
    assert all(q['center']<1. or q['ratio']<2.3 for q in protect)
    del image,small
    thumb=main.with_suffix('.jpg')
    if not thumb.is_file() or thumb.stat().st_mtime_ns<main.stat().st_mtime_ns:
        rw=min(w,1920);rh=rw*5//4
        candidate=source/(city+'-preview.jpg')
        retain(candidate)
        sp.run(['ffmpeg','-loglevel','error','-nostdin','-xerror','-threads','2','-filter_threads','4',
            '-i',str(main),'-map_metadata','-1','-vf',f'scale={rw}:{rh}:flags=lanczos+accurate_rnd+full_chroma_int:out_range=full:out_color_matrix=bt601',
            '-frames:v','1','-q:v','2','-pix_fmt','yuvj444p',str(candidate)],check=True)
        retain(thumb);candidate.rename(thumb)
    preview=info(thumb)
    assert (preview['width'],preview['height'])==(min(w,1920),min(h,2400))
    return dict(title=main.stem,file=main.name,bytes=main.stat().st_size,sha256=log['sha256'],image=dim,
        preview=dict(file=thumb.name,bytes=thumb.stat().st_size,sha256=digest(thumb),image=preview),levels=values,
        directPixels=direct,blendedPixels=w*h-direct,errors=bands,center=protect,samples=p['samples'],guard=pad,halfBlend=edge,
        version=p['engine'],frames=[i['seconds'] for i in log['panels']])
result={city:inspect(city) for city in ('song',)}
record(report,json.loads(json.dumps(result)))
print('原图与展映图均通过',report.name)

