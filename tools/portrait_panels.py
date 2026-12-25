"""将同一透视相机的四块 Cycles 画面合成 16 位 RGB。只在中央重叠带里交叠。"""
from pathlib import Path
import subprocess as sp
import json,time
from pano_panels import digest,retain,png

def is_master(path,w,h):
    if not png(path,w,h):return False
    with path.open('rb') as header:
        header.seek(24)
        return header.read(2)==bytes([16,2])

def rectangles(w,h,d):
    assert w%2==0 and h%2==0 and 0<d<min(w,h)//4
    pw=w//2+d;ph=h//2+d
    return [dict(x=col*(w-pw),y=row*(h-ph),width=pw,height=ph) for row in (0,1) for col in (0,1)]

def border(render,slot):
    # Blender 从图像左下角计，FFmpeg 从左上角计。
    W,H=render.resolution_x,render.resolution_y
    x,y,w,h=[slot[k] for k in ('x','y','width','height')]
    render.use_border=True
    render.use_crop_to_border=True
    render.border_min_x=render.border_min_y=0.
    render.border_max_x=render.border_max_y=1.
    render.border_min_x=x/W;render.border_max_x=(x+w)/W
    render.border_min_y=(H-y-h)/H;render.border_max_y=(H-y)/H

def stitch(parts,w,h,pad,edge,dest):
    assert 1<=edge<pad
    left=w//2;top=h//2
    args=['ffmpeg','-loglevel','error','-xerror','-nostdin','-y','-filter_complex_threads','3']
    for part in parts:args+=['-threads','1','-i',str(part)]
    chain=[]
    def join(a,b,name,dim):
        hor=dim==0
        axis,stack=('X/(W-1)','hstack') if hor else ('Y/(H-1)','vstack')
        blend=f'({axis})*({axis})*(3-2*({axis}))'
        limit=left if hor else top
        def clip(x,n):return f'crop={n}:ih:{x}:0' if hor else f'crop=iw:{n}:0:{x}'
        def band(label):return name+str(label)
        chain.extend([
            f'[{a}]format=gbrp16le,split=2[{band(1)}][{band(2)}]',
            f'[{b}]format=gbrp16le,split=2[{band(3)}][{band(4)}]',
            f'[{band(1)}]{clip(0,limit-edge)}[{band(5)}]',
            f'[{band(2)}]{clip(limit-edge,2*edge)}[{band(6)}]',
            f'[{band(3)}]{clip(pad-edge,2*edge)}[{band(7)}]',
            f'[{band(4)}]{clip(pad+edge,limit-edge)}[{band(8)}]',
            f"[{band(6)}][{band(7)}]blend=all_expr='min(65535,A+(B-A)*{blend}+.5)',format=gbrp16le[{band(9)}]",
            f'[{band(5)}][{band(9)}][{band(8)}]{stack}=inputs=3[{name}]'])
    join('0:v','1:v','upper',0)
    join('2:v','3:v','lower',0)
    join('upper','lower','portrait',1)
    chain.append('[portrait]format=rgb48be[whole]')
    draft=dest.with_name(dest.stem+'-joining.png')
    retain(draft)
    args+=['-filter_complex',';'.join(chain),'-map','[whole]','-map_metadata','-1','-frames:v','1',
        '-threads','3','-pix_fmt','rgb48be','-compression_level','5','-pred','mixed','-color_range','pc',
        '-color_primaries','bt709','-color_trc','iec61966-2-1','-colorspace','rgb',str(draft)]
    sp.run(args,check=True)
    assert is_master(draft,w,h)
    retain(dest);draft.rename(dest)

def record(info,data):
    if info.exists() and json.loads(info.read_text())==data:return
    retain(info)
    info.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')

def capture(scene,output,group,run,meta):
    group.mkdir(parents=True,exist_ok=True)
    output.parent.mkdir(parents=True,exist_ok=True)
    r=scene.render
    w,h=r.resolution_x,r.resolution_y
    pad=w//16;edge=w//48
    meta=dict(meta,width=w,height=h,pad=pad,edge=edge)
    raw=[];reports=[]
    for k,slot in enumerate(rectangles(w,h,pad),1):
        item=group/(str(k)+'.png')
        info=item.with_suffix('.json')
        plan=dict(meta,panel=k,rectangle=slot)
        raw.append(item)
        if info.is_file() and is_master(item,slot['width'],slot['height']):
            log=json.loads(info.read_text())
            if log.get('plan')==plan and log.get('sha256')==digest(item):
                print('SKIP',item.name,flush=True)
                reports.append(log);continue
        retain(item);retain(info)
        border(r,slot)
        r.filepath=str(item)
        print('OPEN',item.name,slot,flush=True)
        start=time.monotonic()
        run(write_still=True)
        assert is_master(item,slot['width'],slot['height']),slot
        log=dict(plan=plan,seconds=round(time.monotonic()-start,2),sha256=digest(item))
        record(info,log);reports.append(log)
        print('DONE',item.name,log['seconds'],item.stat().st_size,flush=True)
    fact=group/'master.json'
    assert len(raw)==len(reports)==4
    if fact.is_file() and is_master(output,w,h):
        log=json.loads(fact.read_text())
        if log.get('panels')==reports and log.get('sha256')==digest(output):
            print('SKIP FINAL',output.name,flush=True);return
    stitch(raw,w,h,pad,edge,output)
    record(fact,dict(plan=meta,panels=reports,sha256=digest(output),file=output.name))
    print('FINAL',output.name,w,h,output.stat().st_size,flush=True)

