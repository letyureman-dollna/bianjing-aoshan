"""分幅渲染完整的等距柱状球面。中心方向与角分辨率不变，每幅单独降噪并保留重叠区。"""
from pathlib import Path
from math import pi
from datetime import date
import struct,hashlib,time,json,subprocess as sp

def digest(p):
    with p.open('rb') as stream:
        h=hashlib.sha256()
        while block:=stream.read(2**20):h.update(block)
        return h.hexdigest()

def png(p,w,h):
    if not p.is_file() or p.stat().st_size<2000:return False
    with p.open('rb') as fp:
        head=fp.read(24)
        fp.seek(-12,2)
        return head[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',head[16:])==(w,h) and b'IEND' in fp.read()

def retain(p):
    if p.is_file() or p.is_symlink():p.unlink()

def layout(width,guard):
    # 每个原始采样点与完整球面上的像素一一对应。避免以不同大小的图块得到半径不同的光晕。
    W=width+2*guard;H=width//2
    assert W%3==0 and H%2==0 and width%192==0
    bands=W//3;halves=H//2
    pw=bands+guard*2;ph=halves+width//24
    panels=[]
    for row in range(2):
        for col in range(3):
            x=col*(bands-guard)
            y=row*(H-ph)
            panels.append(dict(x=x,y=y,w=pw,h=ph,row=row,col=col,
                west=2*pi*(x-guard)/width-pi,east=2*pi*(x+pw-guard)/width-pi,
                south=pi/2-2*pi*(y+ph)/width,north=pi/2-2*pi*y/width))
    return panels

def stitch(parts,panels,width,guard,dest):
    W=width+2*guard;H=width//2
    # 中央接缝区以光滑的三次函数合成。余下像素由各自的原幅直接供给。
    edge=width//96
    args=['ffmpeg','-loglevel','error','-nostdin','-y','-filter_complex_threads','3']
    for part in parts:args+=['-threads','1','-i',str(part)]
    filters=[]
    def cut(source,name,rects):
        labels=[name+str(i) for i in range(len(rects))]
        if len(rects)>1:
            subs=['['+t+'pre]' for t in labels]
            filters.append(f'[{source}]format=gbrp,split={len(rects)}'+''.join(subs))
        else:subs=[f'[{source}]']
        for r,sub,t in zip(rects,subs,labels):
            x,y,w,h=r
            filters.append(f'{sub}crop={w}:{h}:{x}:{y}[{t}]')
        return labels
    def blend(a,b,name,axis):
        p='X/(W-1)' if axis=='x' else 'Y/(H-1)'
        k=f'({p})*({p})*(3-2*({p}))'
        filters.append(f"[{a}][{b}]blend=all_expr='A+(B-A)*{k}+.5'[{name}]")
        return name
    # 将相同方向的两幅重叠区置于同一坐标系。
    for row in (0,1):
        u=[]
        for col in (0,1,2):
            idx=row*3+col;part=panels[idx]
            lo=col*(W//3);hi=lo+W//3
            left=lo+edge*int(col>0);right=hi-edge*int(col<2)
            rs=[]
            if col>0:rs.append((lo-edge-part['x'],0,edge*2,part['h']))
            rs.append((left-part['x'],0,right-left,part['h']))
            if col<2:rs.append((hi-edge-part['x'],0,edge*2,part['h']))
            assert all(x>=0 and x+w<=part['w'] for x,y,w,h in rs)
            u.append(cut(f'{idx}:v','tile'+str(idx),rs))
        items=[u[0][0],blend(u[0][1],u[1][0],'join'+str(row)+'a','x'),u[1][1],
               blend(u[1][2],u[2][0],'join'+str(row)+'b','x'),u[2][1]]
        filters.append(''.join('['+i+']' for i in items)+'hstack=inputs=5[r'+str(row)+']')
    hi=H//2
    a=cut('r0','upper',[(0,0,W,hi-edge),(0,hi-edge,W,edge*2)])
    y0=panels[3]['y']
    b=cut('r1','lower',[(0,hi-edge-y0,W,edge*2),(0,hi+edge-y0,W,H-hi-edge)])
    seam=blend(a[1],b[0],'middle','y')
    filters.append(f'[{a[0]}][{seam}][{b[1]}]vstack=inputs=3,format=rgb24[whole]')
    interim=dest.with_name(dest.stem+'-joined.png')
    retain(interim)
    args+=['-filter_complex',';'.join(filters),'-map','[whole]','-frames:v','1','-threads','2','-compression_level','2',str(interim)]
    sp.run(args,check=True)
    assert png(interim,W,H)
    retain(dest);interim.rename(dest)

def capture(scene,cam,path,meta,run):
    group=path.parent/'panels'/path.stem
    group.mkdir(exist_ok=True,parents=True)
    width=meta['width'];guard=meta['guard']
    panels=layout(width,guard)
    parts=[];reports=[]
    for k,slot in enumerate(panels):
        label=path.stem+'-'+str(k+1)
        piece=group/(label+'.png');info=piece.with_suffix('.json')
        parts.append(piece)
        part={**meta,'rect':slot,'index':k}
        if info.is_file() and png(piece,slot['w'],slot['h']):
            old=json.loads(info.read_text())
            if all(old.get(n)==v for n,v in part.items()) and old.get('sha256')==digest(piece):
                reports.append(old)
                print('PANEL SKIP',label,flush=True)
                continue
        retain(piece);retain(info)
        data=cam.data
        data.longitude_min=slot['west'];data.longitude_max=slot['east']
        data.latitude_min=slot['south'];data.latitude_max=slot['north']
        assert all(abs(a-b)<.000001 for a,b in zip((data.longitude_min,data.longitude_max,data.latitude_min,data.latitude_max),
            (slot['west'],slot['east'],slot['south'],slot['north'])))
        scene.render.resolution_x=slot['w'];scene.render.resolution_y=slot['h']
        scene.render.filepath=str(piece)
        print('PANEL OPEN',label,slot['w'],slot['h'],flush=True)
        start=time.monotonic()
        run(write_still=True)
        assert png(piece,slot['w'],slot['h'])
        part.update(seconds=round(time.monotonic()-start,2),sha256=digest(piece))
        reports.append(part);info.write_text(json.dumps(part,ensure_ascii=False,indent=2)+'\n')
        print('PANEL CLOSE',label,part['seconds'],piece.stat().st_size,flush=True)
    stitch(parts,panels,width,guard,path)
    return [dict(index=p['index'],seconds=p['seconds'],sha256=p['sha256']) for p in reports]

