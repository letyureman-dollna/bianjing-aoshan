"""将双机位解码到每一帧。逐帧校对无损母带的原始像素、封装时刻与左右画面。"""
from pathlib import Path
import json,sys,hashlib,subprocess as sp,os
from fractions import Fraction
import numpy as np
from PIL import Image
root=Path(__file__).resolve().parents[1]
os.chdir(root)
study=Path('data/qa/studies')
dest=Path('delivery/附录/机关对照')
proof=Path('data/qa/validation/studies')
light=proof/'portable'
for p in (dest,proof,light):p.mkdir(exist_ok=True,parents=True)
read=lambda p:json.loads(Path(p).read_text())
def sha(p):
    with open(p,'rb') as f:
        h=hashlib.sha256()
        while data:=f.read(2**20):h.update(data)
    return h.hexdigest()
def ff(path,*more):
    return sp.check_output(['ffmpeg','-hide_banner','-nostdin','-xerror','-loglevel','error','-y','-threads','2','-i',str(path),'-filter_threads','2','-an',*map(str,more)])
def probe(p):
    return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_packets','-of','json',str(p)]))
def verify(p,g,w):
    q=probe(p)
    assert len(q['streams'])==1
    s=q['streams'][0]
    n=g['frames']
    assert s['codec_name']=='h264' and s['pix_fmt']=='yuv420p' and s['width']==w and s['height']==w*9//32
    assert s['r_frame_rate']=='24/1' and s['avg_frame_rate']=='24/1' and Fraction(s['duration_ts'])*Fraction(s['time_base'])==Fraction(n,24)
    assert len(q['packets'])==n
    stamps=sorted(q['packets'],key=lambda r:int(r['pts']))
    assert all(Fraction(r['pts'])*Fraction(s['time_base'])==Fraction(i,24) for i,r in enumerate(stamps))
    assert all(Fraction(r['duration'])*Fraction(s['time_base'])==Fraction(1,24) for r in stamps)
    seek=[i for i,pkt in enumerate(stamps) if 'K' in pkt['flags']]
    assert seek[0]==0 and max(np.diff(seek+[n]))<=12
    return {'bytes':p.stat().st_size,'sha256':sha(p),'size':[w,s['height']],'packets':n,'keyframes':len(seek),'approxMbit':round(float(s['bit_rate'])/1e6,3)}
def decode(p,n,w=320):
    h=90
    rgb=ff(p,'-vf',f'scale={w}:{h}:flags=lanczos+accurate_rnd+full_chroma_int:out_range=full,format=rgb24','-f','rawvideo','pipe:1')
    assert len(rgb)==n*w*h*3,(p,len(rgb),n)
    return np.frombuffer(rgb,dtype='uint8').reshape((n,h,w,3))
def metrics(large,ref):
    delta=np.abs(large.astype('int16')-ref).mean((1,2,3))
    return {'averageError':round(float(delta.mean()),4),'maxError':round(float(delta.max()),4),'maxIndex':int(delta.argmax())}
def work(g):
    key=g['key'];n=g['frames'];src=dest/(key+'.mp4')
    meta=read(study/(key+'-wide.json'))
    assert meta['frames']==n and src.stat().st_size==meta['bytes']
    report={'title':g['title'],'frames':n,'inputs':code,'sides':[],'primary':verify(src,g,3840)}
    low=light/src.name
    if not low.exists() or low.stat().st_mtime<src.stat().st_mtime or 'force' in sys.argv:
        ff(src,'-vf','scale=1920:540:flags=lanczos+accurate_rnd:in_color_matrix=bt709:out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','medium','-pix_fmt','yuv420p','-crf','17','-g','12','-threads','4','-video_track_timescale','24000','-color_primaries','bt709','-colorspace','bt709','-color_trc','iec61966-2-1','-color_range','tv','-movflags','+faststart',low)
    report['compact']=verify(low,g,1920)
    wide=decode(src,n)
    small=decode(low,n)
    for j,side in enumerate(['left','right']):
        raw=study/(key+'-'+str(j)+'.mkv')
        ref=read(raw.with_suffix('.json'))
        assert ref['plan']==meta[side] and ref['taps']>=6 and ref['code']==code
        rows=ref['frames']
        assert len(rows)==n and all(r['f']==i and r['v']==g['ticks'][i][j] for i,r in enumerate(rows))
        if j==0:seconds=[d['t'] for d in rows]
        else:assert seconds==[d['t'] for d in rows]
        hashes=ff(raw,'-vf','vflip','-pix_fmt','rgba','-f','framehash','-hash','sha256','pipe:1').decode().splitlines()
        hashes=[line.split(',')[-1].strip() for line in hashes if not line.startswith('#')]
        assert hashes==[d['pixel'] for d in rows],(key,j,'无损母带逐像素摘要不一致')
        actual=decode(raw,n,160)
        window=slice(j*160,(j+1)*160)
        result={'which':side,'scene':ref['scene'],'taps':ref['taps'],'pixelHashes':len(hashes),'viewpoints':sorted({r['v'] for r in rows}),'primary':metrics(wide[:,:,window],actual),'compact':metrics(small[:,:,window],actual)}
        print(key,side,result,flush=True)
        for label in ['primary','compact']:
            assert result[label]['averageError']<1.8 and result[label]['maxError']<4
        report['sides'].append(result)
    poster=dest/(key+'.jpg')
    ff(src,'-frames:v','1','-vf','scale=1920:540:flags=lanczos:out_range=full','-q:v','2','-pix_fmt','yuvj444p',poster)
    with Image.open(poster) as img:img.load();assert img.size==(1920,540)
    if key=='water':
        spread=proof/'water-178.jpg'
        ff(src,'-vf',r'select=eq(n\,178),scale=1920:540:flags=lanczos:out_range=full','-frames:v','1','-q:v','2','-pix_fmt','yuvj444p',spread)
        with Image.open(spread) as img:img.load();assert img.size==(1920,540)
        report['spread']={'frame':178,'sha256':sha(spread)}
    marks='+'.join('eq(n\\,'+str(i)+')' for i,label in g['marks'])
    ff(src,'-vf','select='+marks+',scale=832:234:flags=lanczos:out_range=full,tile=1x'+str(len(g['marks']))+':padding=4:margin=4:color=0x101826','-frames:v','1','-q:v','2',proof/(key+'.jpg'))
    (proof/(key+'.json')).write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    return report
code=sp.check_output(['node','tools/render-inputs.mjs','tools/pair-capture.mjs'],text=True).strip()
bundle=read('data/assets/studies.json')
listings={g['key']:g for g in bundle['groups']}
assert len(listings)==2
targets=[k for k in sys.argv[1:] if k in listings] or list(listings)
for k in targets:
    g=listings[k]
    report=proof/(k+'.json')
    if 'reuse' in sys.argv and report.exists():
        old=read(report)
        if old.get('inputs')==code and old['primary']['sha256']==sha(dest/(k+'.mp4')) and old['compact']['sha256']==sha(light/(k+'.mp4')) and (k!='water' or old['spread']['sha256']==sha(proof/'water-178.jpg')):
            print('视频已核',k,flush=True)
            continue
    work(g)
if set(targets)==set(listings):
    summary={'checks':'两侧母带逐帧 RGBA 摘要与真实 GPU 读回一致。逐帧解码双画面，按 160 × 90 分别测两侧缩览的平均绝对色差，量程 0–255。','movies':{k:read(proof/(k+'.json')) for k in listings}}
    summary['samples']=sum(g['frames'] for g in listings.values())
    summary['hashes']=sum(sum(r['pixelHashes'] for r in v['sides']) for v in summary['movies'].values())
    assert summary['samples']==672 and summary['hashes']==1344
    (proof/'results.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
    print('全部有效',summary['samples'],summary['hashes'])

