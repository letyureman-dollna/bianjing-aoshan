"""在已成形的龙筒上布灯。通过鳞面求交确定支架长度，避开髯须、覆鳞、爪和相邻灯盏。"""
from dragon_ridges import *
from mathutils.bvhtree import BVHTree
from collections import defaultdict
from math import floor
from random import uniform as rand,choice,random as rnd

def surface(obj):
    mesh=obj.data
    return BVHTree.FromPolygons([v.co[:] for v in mesh.vertices],[p.vertices[:] for p in mesh.polygons])

class Lamplighter:
    def __init__(self,cloth):
        self.cloth=cloth
        name=cloth.name
        self.side=1 if name=='L' else 2
        self.skin=surface(core.objects['Dragon_'+name])
        self.obstructions=[surface(core.objects[n+'_'+name]) for n in ('DragonCrest','DragonPaws','Head')]
        self.cells=defaultdict(list)
        self.stride=.35
        self.marks=[]
        self.large=[]
    def cell(self,p):
        return tuple(floor(x/self.stride) for x in p)
    def propose(self,f,a,rad,main=False):
        cloth=self.cloth
        t=cloth.t(f)
        c,z,front=cloth.ring(f)
        r=cloth.width(t)
        outward=unit(z*sin(a)+front*cos(a))
        # 在外侧向内投射，最外层的鳞缘和腹甲都可承托支架。
        p,n,*_=self.skin.ray_cast(c+outward*r*1.31,-outward,r*.589)
        if p is None:return False
        if n.dot(outward)<0:n=-n
        if n.dot(outward)<.434:n=outward
        up=V((0.,0.,1.))
        # 托盘始终朝上。底面的铜架额外向外挑出，给火舌留空。
        q=p+outward*(rad*((2.09 if main else 1.39)+max(0.,-outward.z)*.52))+up*(.59*rad)
        clearance=rad*(1.85 if main else 1.16)
        for tree in self.obstructions:
            if tree.find_nearest(q,clearance)[0] is not None:return False
        if self.skin.find_nearest(q,rad*1.027)[0] is not None:return False
        i,j,k=self.cell(q)
        for dx in (-1,0,1):
            for dy in (-1,0,1):
                for dz in (-1,0,1):
                    for x,y,z,w in self.cells.get((i+dx,j+dy,k+dz),()):
                        if (x-q.x)**2+(y-q.y)**2+(z-q.z)**2<(clearance+w)**2:return False
        self.cells[(i,j,k)].append((*q,clearance))
        (self.large if main else self.marks).append((p-outward*rad*.304,q,rad,t))
        return True
    def arrange(self):
        fabric=self.cloth
        # 顺龙腰挑出 72 盏大灯，余灯分布于鳞面花心、两翼与腹甲。
        for k in range(72):
            row=5.+(fabric.rows-14)*k/71
            for trial in range(30):
                f=row+.31*sin(2.69*trial)*(1.+trial/6.)
                a=-.764+fabric.twist(f)+.056*trial*cos(2.94*trial)
                if self.propose(f,a,.118*fabric.width(fabric.t(f)),True):break
        assert len(self.large)==72,(fabric.name,len(self.large))
        sites=[]
        for row in range(4,fabric.rows-5):
            for col in range(fabric.cols):
                # 斜对的两枚小灯与一枚花心灯组成一组。第四枚优先放在外弯和肩背。
                theta=-.975+fabric.step*(col+.5*(row%2))+fabric.twist(row)
                for priority,(x,y,scale) in enumerate(((0,.712,1.18),(-.431,.531,.853),(.431,.531,.853),(0,.311,.815),(.729,.716,.65),(-.729,.716,.65))):
                    a=theta+fabric.step*x*(.599+.108*sin(pi*y))
                    f=row+1.384*y-.56*y*abs(x)**1.931+.114*x*x-.209
                    r=fabric.width(fabric.t(f))
                    phase=sin((row*157+col*389+priority*71)*3.182)
                    rad=(.0398+.00305*phase)*scale*max(.278,r**.86)
                    # 未露出金边的腹面减少亮点，尽量保留完整的卷焰。
                    rank=priority+.43*phase+(.533 if col>=17 else 0)-.206*r
                    sites.append((rank,f,a,rad))
        for _,f,a,r in sorted(sites):
            if len(self.marks)==10000:break
            self.propose(f,a,r)
        assert len(self.marks)==10000,(fabric.name,len(self.marks))
        # 维持其余灯景的随机序列。先后顺序保持沿龙身由首至尾。
        for p,q,r,t in sorted(self.marks,key=lambda v:v[3]):
            rand(.12,.88);rnd()
            core.point(q,r,choice([0,0,0,1,2]),t,self.side)
        for p,q,r,t in self.large:core.point(q,r,1,t,self.side)
        with batch('DragonWicks_'+fabric.name):
            for p,q,r,t in self.marks:fixture(p,q,r,False)
            for p,q,r,t in self.large:fixture(p,q,r,True)
        record=core.info['dragons'][fabric.name]
        record.update(wicks=len(self.marks),lotusCups=len(self.large))
        print('DRAGON LAMPS',fabric.name,record,flush=True)

def fixture(base,q,r,main):
    n=28 if main else 8
    up=V((0,0,1))
    rays=[V((cos(tau*j/n),sin(tau*j/n),0)) for j in range(n)]
    def level(s,h,flute=0):
        return [q+r*((s+flute*cos(tau*7*j/n))*ray+up*h) for j,ray in enumerate(rays)]
    toward=q-base
    lateral=V((toward.x,toward.y,0))
    lateral=unit(lateral) if lateral.length>.001 else V((1,0,0))
    def stem(size,stop,ma,n):
        if toward.z>r*1.32:
            rod(base,stop,size,ma,n,caps=False)
            return
        # 侧面和腹面的灯架在盏外转弯，从下方承托，不穿过火焰。
        shoulder=q-lateral*r*(1.456 if main else 1.107)-up*r*.773
        if main:
            tube(curve([base,shoulder+up*r*.478,shoulder,stop],4),size,ma,n)
            ball(shoulder,size*1.14,'chased',9,5)
        else:
            tube([base,shoulder,stop],size,ma,n)
    if not main:
        # 中央保留灯油的凹面，近处再加旋压铜唇、油面与焰心。
        stem(r*.21,q-up*r*.814,'brassShadow',5)
        shell([level(.036,-.892),level(1.045,-.514)],RUST)
        shell([level(1.045,-.514),level(1.082,-.37)],FOIL)
        return
    stem(r*.159,q-up*r*.955,'brassShadow',9)
    bowl=[level(s,h,f) for s,h,f in [(.251,-1.227,0),(.671,-1.057,.052),(.716,-.821,.077),(1.073,-.691,.114),(1.201,-.485,.134),(1.109,-.359,.129),(.931,-.473,.118),(.801,-.627,.026),(.087,-.681,0)]]
    shell(bowl,FOIL)
    for k in (2,5):
        edge(bowl[k]+bowl[k][:1],r*(.077 if k==5 else .053),'leaf' if k==5 else RUST,6)
    for k in range(7):
        ball(bowl[4][4*k],r*.118,'coral' if k%2 else 'leaf',8,4)
        taper([row[4*k] for row in bowl[:6]],r*.044,'leaf',5,1)

def warm_flame(c,r,material,rich):
    # 与实时绘制共用收尖比例。小灯盏有亮铜唇、深色油面和内收的火根。
    n=14 if rich else 9
    rays=[V((sin(tau*k/n),cos(tau*k/n),0)) for k in range(n)]
    def ring(scale,h,drift=0.):
        return [c+r*(scale*ray+V((drift,0,h))) for ray in rays]
    if not rich:
        shell([ring(1.092,-.51),ring(1.092,-.371),ring(.947,-.348),ring(.853,-.547)],'chased',flip=True)
        shell([ring(.883,-.464),ring(.003,-.461)],'dragonNight',flip=True)
    levels=[(-.55,.146),(-.331,.447),(.067,.624),(.455,.519),(.962,.321),(1.44,.147),(1.922,.012)]
    phase=56.31*c.x-31.22*c.z-8.287*c.y
    reach=.974+.153*sin(phase*.361)+.081*cos(phase*1.63)
    shell([ring(scale*(.962+.117*cos(phase*.713)),(h+.386)*reach-.386,(.122+.082*sin(phase))*max(0,h)**1.49) for h,scale in levels],material,flip=True)
