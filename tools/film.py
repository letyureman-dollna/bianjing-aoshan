"""汴京鳌山。对照净画核验题签版的时间线、声画位置、亮度与章节。
--trial=3 只合成前三段，在检查目录预览。--publish 核验通过后才替换交付文件。
"""
from pathlib import Path
from fractions import Fraction
from datetime import date
from hashlib import sha256
from scipy.io import wavfile
from captions import optional_track
import json,os,sys,subprocess as sp,shutil
import numpy as np
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
os.chdir(ROOT)
qa=Path('data/qa/film')
reel=qa/'revised'
dest=Path('delivery')
FPS=24
from film_io import read,digest,retire,send,log,stamp,probe
args=sys.argv[1:]
trial=next((int(s.split('=')[1]) for s in args if s.startswith('--trial=')),0)
allshots=read(Path('art/cinema/shots.json'))
assert all(s['scene']=='song' for s in allshots) and len(allshots)==17 and sum(s['seconds'] for s in allshots)==72
assert 0<=trial<=len(allshots)
shots=allshots[:trial] if trial else allshots
out=reel/('try-'+str(trial) if trial else 'masters')
out.mkdir(exist_ok=True,parents=True)
parts=[(1,'指间飞泉'),(3,'汴京鳌山'),(4,'三门檐灯'),(7,'山后辘轳'),(10,'水路剖视'),(11,'两尊彩像'),(13,'风中百戏'),(15,'双龙飞走')]
parts=[(k,t) for k,t in parts if k<=len(shots)]
gold=[];meta=[];tags=[];cuts=[];borders=[0];tracks={'reels':[],'clean':[]}
sig=sp.check_output(['node','tools/render-inputs.mjs','tools/film-capture.mjs','art/cinema/shots.json'],text=True).strip()
for k,shot in enumerate(shots,1):
    info=read(reel/'review'/('%02d.json'%k))
    assert info['sig']==sig
    for channel in tracks:
        p=reel/channel/('%02d.h264'%k)
        r=read(p.with_suffix('.h264.json'))
        assert r['sig']==sig and r['shot']==shot and r['plan']==info['plan']
        assert r['bytes']==p.stat().st_size and r['digest']==digest(p)
        assert r['width']==3840 and r['height']==2160 and r['fps']==FPS and r['samples']>=8
        assert r['count']==len(info['stats'])==int(shot['seconds']*FPS)
        tracks[channel].append(p)
    sec=borders[-1]/FPS
    cuts.append(borders[-1])
    inner=shot.get('insert')
    if inner:
        assert 0<inner['frame']<r['count']
        cuts.append(borders[-1]+inner['frame'])
        assert abs(inner['start']-shot['start']-shot['rate']*inner['frame']/FPS)<1.e-5
    for f,rec in enumerate(info['stats']):
        assert f==rec['f'] and rec['std']>1
        action=inner if inner and f>=inner['frame'] else shot
        start=inner['frame'] if action is inner else 0
        t=action['start']+action['rate']*(f-start)/FPS
        assert abs(rec['t']-t)<.014
        gold.append(rec['y'])
    borders.append(borders[-1]+r['count'])
    if shot['caption']:
        start=sec+(1.14 if shot.get('type')=='title' else .225)
        end=borders[-1]/FPS-(.84 if shot.get('type')=='end' else .23)
        assert start<end
        tags.append((start,end,*shot['caption']))
    meta.append(dict(sequence=k,first=borders[-2],frames=r['count'],samples=r['samples'],views=[shot['view']]+([inner['view']] if inner else []),cutAt=inner and inner['frame'],signature=info['plan']))
n=borders[-1];duration=n/FPS
assert len(gold)==n
if not trial:assert n==1728 and len(cuts)==19 and len(tags)==12
rate,wave=wavfile.read(qa/'score.wav',mmap=True)
assert rate==48000 and wave.shape==(72*rate,2)
srt=out/'上元灯录.srt'
srt.write_text(''.join(str(k)+'\n'+stamp(a)+' --> '+stamp(b)+'\n'+v+'\n'+txt+'\n\n' for k,(a,b,v,txt) in enumerate(tags,1)),encoding='utf-8-sig')
chapters=[';FFMETADATA1','title=上元灯录 · 汴京鳌山','album=汴京鳌山','comment=依孟元老《东京梦华录》卷六作三维推演。拨叉、桶槽与分水方式属创作设计。']
for j,(k,title) in enumerate(parts):
    stop=borders[parts[j+1][0]-1] if j<len(parts)-1 else n
    chapters+=['[CHAPTER]','TIMEBASE=1/24',f'START={borders[k-1]}',f'END={stop}','title='+title]
metadata=out/'chapters.ffmeta'
metadata.write_text('\n'.join(chapters)+'\n')
ff=['ffmpeg','-nostdin','-v','error','-xerror','-y']
def cut(channel,output):
    clean=channel=='clean'
    sub=clean and tags
    title='上元灯录 · 汴京鳌山'+(' · 净画' if clean else '')
    retire(output)
    cmd=[*ff,'-r','24','-f','h264','-i','pipe:0','-i',str(qa/'score.wav'),'-f','ffmetadata','-i',str(metadata)]
    if sub:cmd+=['-i',str(srt)]
    cmd+=['-map','0:v:0','-map','1:a:0','-map_metadata','2','-map_chapters','2','-metadata','title='+title]
    if sub:cmd+=['-map','3:s:0','-c:s','mov_text','-disposition:s:0','0','-metadata:s:s:0','language=zho','-metadata:s:s:0','handler_name=简体中文 · 可选字幕']
    cmd+=['-c:v','copy','-bsf:v','setts=pts=N*512:dts=N*512:duration=512:time_base=1/12288','-video_track_timescale','12288','-c:a','aac','-b:a','288k','-ar','48000','-ac','2','-metadata:s:a:0','language=zho','-metadata:s:v:0','language=zho','-movflags','+faststart','-t',str(duration),str(output)]
    with sp.Popen(cmd,stdin=sp.PIPE) as child:
        for p in tracks[channel]:
            with p.open('rb') as src:shutil.copyfileobj(src,child.stdin,2**20)
        child.stdin.close()
        if child.wait():raise RuntimeError('封装失败')
    print(output,'已写入',output.stat().st_size,flush=True)
def decode(path):
    frames=sp.check_output([*ff,'-threads','4','-filter_threads','2','-i',str(path),'-map','0:v','-an','-vf','scale=192:108:flags=area+accurate_rnd:in_color_matrix=bt709:out_range=pc,format=rgb24','-f','rawvideo','pipe:1'])
    assert len(frames)==n*192*108*3
    return np.frombuffer(frames,'uint8').reshape((n,108,192,3))
def compare(a,b):
    vals=np.empty(len(a))
    for i in range(0,len(a),60):
        vals[i:i+60]=np.abs(a[i:i+60].astype(np.int16)-b[i:i+60]).mean(axis=(1,2,3))
    return vals
def stats(values):return dict(mean=round(float(values.mean()),4),maximum=round(float(values.max()),4),index=int(values.argmax()))
def check(p,channel):
    clean=channel=='clean';lite=channel=='1080'
    d=probe(p,'-show_streams','-show_chapters','-show_format')
    v,a=d['streams'][:2]
    title=d['format']['tags']['title']
    packets=probe(p,'-select_streams','v:0','-show_packets','-show_entries','packet=pts,dts,duration,flags')['packets']
    ticks=sorted(packets,key=lambda x:int(x['pts']))
    assert len(packets)==int(v['nb_frames'])==n
    assert Fraction(v['time_base'])==Fraction(1,12288)
    assert all(int(x['pts'])==i*512 and int(x['duration'])==512 for i,x in enumerate(ticks))
    if not lite:assert all(int(x['pts'])==int(x['dts']) for x in packets)
    assert all('K' in ticks[i]['flags'] for i in (cuts if lite else borders[:-1]))
    assert (v['width'],v['height'])==((1920,1080) if lite else (3840,2160))
    assert v['codec_name']=='h264' and v['r_frame_rate']==v['avg_frame_rate']=='24/1'
    assert (v['color_space'],v['color_range'],v['color_primaries'],v['color_transfer'],v['pix_fmt'])==('bt709','tv','bt709','iec61966-2-1','yuv420p')
    assert float(v['duration'])==duration
    assert a['codec_name']=='aac' and a['channels']==2 and a['sample_rate']=='48000' and abs(float(a['duration'])-duration)<.024
    assert len(d['chapters'])==len(parts)
    for (k,text),m in zip(parts,d['chapters']):
        assert m['tags']['title']==text and abs(float(m['start_time'])-borders[k-1]/FPS)<.002
    subs=[s for s in d['streams'] if s['codec_type']=='subtitle']
    assert len(subs)==int(bool(clean and tags))
    if subs:
        assert subs[0]['disposition']['default']==0 and subs[0]['codec_name']=='mov_text'
        subs=sp.check_output([*ff,'-i',str(p),'-map','0:s:0','-f','srt','pipe:1']).decode('utf-8-sig').replace('\r','')
        assert subs.strip()==srt.read_text(encoding='utf-8-sig').strip()
    pcm=sp.check_output([*ff,'-i',str(p),'-map','0:a:0','-f','f32le','pipe:1'])
    audio=np.frombuffer(pcm,'<f4').reshape(-1,2)
    assert abs(len(audio)-round(48000*duration))<=1024 and np.isfinite(audio).all()
    end=min(len(audio),round(48000*duration))
    corr=[float(np.corrcoef(audio[:end,i],wave[:end,i])[0,1]) for i in range(2)]
    assert min(corr)>.98
    d['format']['filename']=p.name
    d.update(frame_timing=dict(first=ticks[0],last=ticks[-1],clock='12288 Hz, 512 ticks per frame',cuts=cuts,blocks=meta,keyframes=sum('K' in r['flags'] for r in ticks)),
        sha256=digest(p),audioDecoded=dict(samples=len(audio),peak=float(np.max(np.abs(audio))),correlation=corr,sha256=sha256(pcm).hexdigest()))
    visuals=decode(p)
    motion=compare(visuals[1:],visuals[:-1])
    if clean:
        means=visuals.mean(axis=(1,2))@np.array([.2126,.7152,.0722])
        err=stats(np.abs(means-np.array(gold)))
        d['captureLumaError']=err
        print('源与净画亮度误差',err,flush=True)
        assert err['mean']<2.8 and err['maximum']<7
        assert float(means.min())>3
        d['maxStepInsideCut']=stats(np.where(np.isin(np.arange(1,n),cuts),0,motion))
        d['duplicateFrames']=np.where(motion<.001)[0].tolist()
        assert not d['duplicateFrames'],d['duplicateFrames']
    print(title,len(ticks),'帧',len(d['chapters']),'章','配乐相关度',min(corr),'画面最大变化',stats(motion),'时长',duration,flush=True)
    return d,visuals
if __name__=='__main__':
    labelled=out/'汴京鳌山.mp4'
    clean=out/'上元灯录-净画.mp4'
    low=out/'上元灯录-1080p.mp4'
    for name,path in [('reels',labelled),('clean',clean)]:
        if not ('--reuse' in args and path.exists()):cut(name,path)
    if tags:optional_track(clean)
    first,plain=check(clean,'clean')
    main,caption=check(labelled,'reels')
    assert first['audioDecoded']==main['audioDecoded']
    safe=np.array([(k not in (1,10,17)) for k,shot in enumerate(shots,1) for _ in range(round(shot['seconds']*FPS))])
    if safe.any():
        err=stats(compare(plain[safe,:55],caption[safe,:55]))
        main['upperCompositionError']=err
        assert err['mean']<1.8 and err['maximum']<4,err
    del plain
    outputs=[('master-check',main),('clean-check',first)]
    for key,value in outputs:log(out/(key+'.json'),value)
    if '--publish' in args and not trial:
        for p,target in [(labelled,dest/labelled.name),(metadata,qa/'chapters.ffmeta')]:
            send(p,target)
            assert digest(p)==digest(target)
        for key,value in outputs:log(qa/(key+'.json'),value)
        print('已核对汴京鳌山成片',len(cuts),'镜',n,'帧',duration,'秒',flush=True)

