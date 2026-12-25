"""龙灯上的细金边、分瓣鬣片和弯角。沿曲线平行传送截面，避免转折处翻面。"""
from icon_forms import *
from icon_clay import Clay

JADE='dragonJade';SEA='dragonSea';FOIL='dragonFoil';RED='dragonLacquer'
NOIR='dragonNight';TUSK='dragonIvory';HORN='litHorn';RUST='dragonOchre'
BEAD='ricePearl';TILE='kingScale';FIN='lotusFlame'
def reflected(ps,d):
    return [V((x*d,y,z)) for x,y,z in ps]
def shoot(ps,width,mat,facets=9,steps=5,tail=.026,bulge=.128):
    path=curve(ps,steps) if steps>1 else ps
    def w(t):return width*(tail+(1-tail)*(1.-t)**.667+bulge*sin(pi*t)**1.81)
    tube(path,w,mat,facets)
    return path
def taper(ps,width,mat,facets=8,steps=5):
    path=curve(ps,steps) if steps>1 else ps
    tube(path,lambda t:width*(.042+.958*sin(pi*t)**.643),mat,facets)
    return path
def edge(ps,w,mat=FOIL,n=6):
    return tube(ps,w,mat,n)
def ripple(ps,radius,ma=RED,face=(0,-1,0),depth=.51,edgeMat=HORN,band=0,thin=False,iterations=5):
    """翻卷的髯、眉、鬣。中央脊和两侧叶缘各有一道独立的金线。"""
    n=10 if thin else 16
    pts=curve(ps,iterations)
    # 叶根从一尖起笔，接回鬣片，避免近看出现空心的管口。
    length=len(pts)
    pts=[pts[0],pts[0].lerp(pts[1],.18),pts[0].lerp(pts[1],.54)]+pts[1:]
    rows=[];u=V(face)
    for j,p in enumerate(pts):
        t=([0.,.18,.54][j] if j<3 else j-2)/(length-1)
        axis=unit(pts[min(j+1,len(pts)-1)]-pts[max(0,j-1)])
        x=u.cross(axis).normalized()
        if x.length<.01:x=axis.orthogonal().normalized()
        u=axis.cross(x)
        roll=.398*sin(pi*t*1.637)*(1 if band%2==0 else -1)
        a=x*cos(roll)+u*sin(roll)
        b=axis.cross(a)
        w=radius*(.008+(1.-t)**.651*(.661+.741*sin(pi*t))*(1+.063*sin(t*15+band)))
        w*=.004+.996*sin(.5*pi*min(t/.109,1.))**.769
        def pnt(q):
            v=sin(q)
            flute=1+.12*cos(6*q+pi+.453*sin(t*4.96))+.056*cos(10*q+pi)
            return p+w*(a*cos(q)+b*depth*v*flute)
        rows.append([pnt(tau*k/n) for k in range(n)])
    if ma==FIN:
        for m in range(2):
            plane=[[row[(i+m*(n//2))%n] for i in range(n//2+1)] for row in rows]
            grid(plane,FIN,medallion(2))
    else:shell(rows,ma)
    if edgeMat:
        width=.075*radius
        for i in ([n//4] if thin else [0,n//4,n//2]):
            pts0=[row[i] for row in rows]
            tube(pts0,lambda t:width*(.017+sin(pi*t)**.649),edgeMat if i!=n//4 or ma!=FIN else 'leaf',5)
        if not thin:
            for i in (2,6):
                pts0=[row[i] for row in rows]
                tube(pts0,lambda t:.038*radius*(.026+sin(pi*t)**.749),RUST if ma!=RED else FOIL,4)
    return rows

def plume(pts,w,col,face,trim=HORN,n=5):
    return ripple(pts,w,col,face,.431,trim,0,True,n)

def barb(points,w,material=TUSK,facets=14,steps=6):
    path=curve(points,steps)
    def r(u):
        return w*(.002+(1-u)**.716*(1.+.237*sin(pi*u)*(.979-u)))
    out=section(path,r,lambda t:.928*r(t),(.511,-.673,.124),material,facets,flutes=lambda f,p:1+.018*cos(5*p+f))
    ring=out[2]
    tube(ring+ring[:1],lambda t:w*.041*(1+.111*cos(9*tau*t)),FOIL,5)
    return out

def torque(c,axis,r,ma=FOIL,n=32,h=.012):
    c=V(c);axis=unit(axis)
    a=axis.orthogonal().normalized()
    b=axis.cross(a)
    tube([c+r*(a*sin(t*tau)+b*cos(t*tau)) for t in samples(n)],h,ma,6)

class ChasedSurface:
    """在合并后的外壳上取点。雕线、压边和宝石都沿实际表面生长。"""
    def __init__(self,clay,material,rounds=3):
        from mathutils.bvhtree import BVHTree
        initial=len(core.mesh.v)
        face=len(core.mesh.f)
        vs=clay.finish(material,rounds=rounds)
        self.tree=BVHTree.FromPolygons(vs.tolist(),[[i-initial for i in f] for f in core.mesh.f[face:]])
    def reach(self,c,ray,height=.0,limit=.68):
        c=V(c);ray=unit(ray)
        # 由骨心向外，取首个交点。不会碰到隔壁爪趾上方的凸起。
        p,n,_,_=self.tree.ray_cast(c,ray,limit)
        if p is None:
            p,n,_,_=self.tree.find_nearest(c)
        if n.dot(ray)<0:n=-n
        return p+n*height
    def nearest(self,p,height=.0):
        q,n,_,_=self.tree.find_nearest(V(p))
        return q+n*height
    def bezel(self,c,axis,width,material=FOIL,rings=36,gap=.003):
        u=unit(axis).orthogonal().normalized()
        v=unit(axis).cross(u).normalized()
        pts=[self.reach(c,u*cos(tau*t)+v*sin(tau*t),gap) for t in samples(rings)]
        edge(pts,width,material,7)
        return pts
    def badge(self,c,dir,w,h,ma='coral',rim='chased',n=14):
        pos=self.reach(c,dir,.005)
        p,normal,_,_=self.tree.find_nearest(pos)
        if normal.dot(dir)<0:normal=-normal
        with at(T(*pos)@V((0,-1,0)).rotation_difference(normal).to_matrix().to_4x4()):
            cabochon((0,0,0),w,h,ma,rim,n)
        return pos
