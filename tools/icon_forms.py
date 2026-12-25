"""彩塑工艺的共用网格。雕线、捶揲花叶、攒珠、绶带均保留体积或曲面。"""
import mesh as core
from mesh import *
from math import exp
def unit(v):return V(v).normalized()
def samples(n):return (i/n for i in range(n+1))
def interp(knots,t):
    """非等距剖面。用相邻两段的斜率限幅，轮廓极值处保持水平切线。"""
    if t<=knots[0][0]:return knots[0][1:]
    if t>=knots[-1][0]:return knots[-1][1:]
    i=1
    while knots[i][0]<t:i+=1
    a,b=knots[i-1:i+1]
    prev=knots[max(i-2,0)];nxt=knots[min(len(knots)-1,i+1)]
    d=b[0]-a[0];v=(t-a[0])/d;v2=v*v
    def slope(s,t):return 0 if s*t<=0 else 2*s*t/(s+t)
    out=[]
    for k in range(1,len(a)):
        q=(b[k]-a[k])/d
        du=slope(q,(a[k]-prev[k])/(a[0]-prev[0])) if a!=prev else q
        dv=slope(q,(nxt[k]-b[k])/(nxt[0]-b[0])) if nxt!=b else q
        out.append(mix(a[k],b[k],v2*(3-2*v))+d*v*(v-1)*((v-1)*du+v*dv))
    return out
def bylen(points,f):
    path=[V(p) for p in points]
    lens=np.cumsum([0.]+[(b-a).length for a,b in zip(path,path[1:])])
    i=max(1,min(len(path)-1,int(np.searchsorted(lens,lens[-1]*f))))
    return path[i-1].lerp(path[i],(lens[-1]*f-lens[i-1])/max(.00001,lens[i]-lens[i-1]))
def shell(rows,ma,uv=identity,flip=False,projection=None,sm=True):
    """一圈共享同一组起止点法线，仅在 UV 中保留接缝。"""
    ny=len(rows)-1;nx=len(rows[0])
    start=verts([p for row in rows for p in row])
    for j in range(ny):
        for i in range(nx):
            a=start+j*nx+i;b=start+j*nx+(i+1)%nx
            ids=(a,b,b+nx,a+nx)
            if projection:
                coords=[projection(rows[y][x%nx]) for x,y in [(i,j),(i+1,j),(i+1,j+1),(i,j+1)]]
            else:
                coords=(uv(i/nx,j/ny),uv((i+1)/nx,j/ny),uv((i+1)/nx,(j+1)/ny),uv(i/nx,(j+1)/ny))
            core.mesh.poly(ids[::-1] if flip else ids,ma,coords[::-1] if flip else coords,sm)
def section(path,width,depth,ref,ma,n=16,uv=identity,shift=None,flutes=None):
    """沿骨架展开放样，局部第一轴沿 ref 在截面上的投影。"""
    path=[V(p) for p in path];rows=[]
    for j,p in enumerate(path):
        f=j/(len(path)-1)
        axis=unit(path[min(j+1,len(path)-1)]-path[max(j-1,0)])
        a=V(ref(f) if callable(ref) else ref)
        b=axis.cross(a).normalized()
        if b.length<.0001:b=axis.orthogonal().normalized()
        a=b.cross(axis)
        x=width(f) if callable(width) else width
        y=depth(f) if callable(depth) else depth
        if shift:p+=V(shift(f))
        row=[]
        for k in range(n):
            phi=k*tau/n
            r=flutes(f,phi) if flutes else 1
            row.append(p+(x*a*cos(phi)+y*b*sin(phi))*r)
        rows.append(row)
    shell(rows,ma,uv)
    return rows
def trim(ps,r=.009,mat='chased',n=5,s=5):
    tube(curve(ps,s) if s>1 else ps,r,mat,n)
def wick(ps,w,ma='chased',n=6,s=5,l=.08):
    trim(ps,lambda t:w*(l+(1-l)*sin(pi*t)**.64),ma,n,s)
def strand(path,n,r,ma='ricePearl',cord='chased',facets=7,lat=5,start=0,end=1):
    ps=[V(p) for p in path]
    if cord:tube(ps,.36*(r(.5) if callable(r) else r),cord,5)
    for j in range(n):
        t=mix(start,end,j/max(1,n-1));sz=r(t) if callable(r) else r
        ball(bylen(ps,t),sz,ma(j) if callable(ma) else ma,facets,lat)
def tab(i,u0=0,v0=0,w=1,h=1):
    return lambda u,v:medallion(i)(u0+u*w,v0+v*h)
def repp(i,repeats=2,v0=0,h=1):
    # 对称排花时让相邻纹样在边线上接合。
    return lambda u,v:medallion(i)(1-abs(1-((u*repeats)%2)),v0+v*h)
def pearl_drop(pt,h,r,ma='kingfisher',n=11):
    with at(T(*pt)):
        lathe((0,0,0),[(z*h,s*r) for z,s in [(-1,.008),(-.951,.477),(-.824,.86),(-.68,1),(-.52,.924),(-.275,.59),(-.102,.292),(0,.01)]],ma,n)
        ring((0,0,-h*.245),r*.62,r*.13,'chased','xy',n,5)
        ball((0,0,-.057*h),.389*r,'chased',8,5)
def cabochon(c,w,h,m='kingfisher',rim='chased',n=14):
    x,y,z=c
    ball(c,(w,w*.36,h),rim,n,6)
    ball((x,y-w*.203,z),(w*.799,w*.454,h*.808),m,n,8)
    tube([(x+w*.792*cos(t*tau),y-w*.276,z+h*.807*sin(t*tau)) for t in samples(n+4)],.065*w,'leaf',5)
def petal(w,h,d,mat='chased',ridge='leaf',uv=identity,sides=6,steps=7,twist=0):
    # 局部叶尖朝 +Z，正面朝 -Y。瓣心下凹，双肩反曲，留出捶打痕迹。
    def pt(u,v):
        x=2*u-1
        return (x*w*(.045+sin(pi*v**1.17)**.66)+twist*v*v,
          -d*(.463*sin(v*pi)+.649*x*x*sin(pi*v)+.88*v**4)+d*.067*cos(2*pi*x)*sin(pi*v),
          h*v-h*.095*x*x*sin(pi*v))
    rows=[[pt(u,v) for u in samples(sides)] for v in samples(steps)]
    grid(rows,mat,uv)
    if ridge:
        wick([pt(.5,v) for v in samples(steps)],.063*w,ridge,5,1)
    return rows
def rosette(pos,r,coreMat='coral',petalMat='chased',count=8,stage=1):
    with at(T(*pos)@S(r)):
        ball((0,.046,0),(.879,.164,.879),'brassShadow',count*2,6)
        for j in range(count):
            with at(Ry(tau*j/count)@T(0,-.012,.124)):
                petal(1.553/count,.88,.292,petalMat,None,sides=4,steps=5)
        if stage>=2:
            for j in range(count):
                with at(Ry(tau*(j+.5)/count)@T(0,-.166,.069)):
                    petal(1.094/count,.603,.28,'leaf',None,sides=4,steps=4)
        cabochon((0,-.241,0),.36,.36,coreMat,n=10)
def streamer(pts,width,tile,trimMat='chased',twist=.6,n=9,steps=6,thin=False,cloth='kasaya',flair=0):
    path=curve(pts,steps)
    rows=[]
    last=None
    for j,p in enumerate(path):
        t=j/(len(path)-1)
        direction=unit(path[min(j+1,len(path)-1)]-path[max(j-1,0)])
        xx=V((0,1,0)).cross(direction)
        if xx.length<.07:xx=last.copy() if last else direction.orthogonal()
        xx.normalize()
        if last and xx.dot(last)<0:xx=-xx
        last=xx.copy()
        up=direction.cross(xx)
        roll=twist*sin(t*tau*1.266-.87)+.231*cos(t*tau*2.291)
        x=xx*cos(roll)+up*sin(roll);y=up*cos(roll)-xx*sin(roll)
        w=width(t) if callable(width) else width
        row=[]
        for u in samples(n):
            a=u-.5
            offset=w*(.127*cos((a+.032*sin(t*8))*1.63*pi)+.042*sin(t*5+4.3*pi*a)+a*a*.066)
            row.append(p+a*w*x+y*offset-direction*(flair*w*t**13*(1-abs(2*a))))
        rows.append(row)
    length=sum((x-y).length for x,y in zip(path,path[1:]))
    turns=max(1,round(length/(width(.5) if callable(width) else width)*.278))
    # 纹样沿带长反复，保留布纹分辨率。
    grid(rows,cloth,lambda u,v:medallion(tile)(.29+.37*u,1-abs(1-(v*turns)%2)),flip=True)
    if trimMat:
        for i in (0,-1):
            tube([row[i] for row in rows],.0052 if thin else .0097,trimMat,5)
    return rows
