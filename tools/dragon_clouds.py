"""烛龙背后的云头与圆屏。金属包边沿云气平滑收束，灯位不随装饰移动。"""
from dragon_ridges import *

def cloud(x,y,z,sz,reverse=False):
    with at(T(x,y,z)@S(sz)):
        side=-1 if reverse else 1
        def line(ps):return reflected([(a,-.004,b) for a,b in ps],side)
        p=line([(-1.501,.246),(-1.669,.38),(-1.879,.279),(-1.736,.081),(-1.974,-.031),(-2.332,.133),(-2.383,.489),(-2.08,.794),(-1.433,.796),(-.838,1.257),(-.278,1.338),(.187,.94),(.124,.536),(-.256,.443),(-.397,.723),(-.188,.81)])
        # 沿同一曲线放样深青掐丝与薄金边。
        ripple(p,.126,'malachite',(0,-1,0),.553,'chased',1,False,5)
        p=line([(-2.199,.017),(-1.617,-.013),(-.841,.068),(-.153,.008),(.552,.157),(1.332,.406),(2.082,.303),(2.499,.393),(2.919,.681)])
        ripple(p,.092,FOIL,(0,-1,0),.62,HORN,0,False,5)
        q=line([(.168,.917),(.711,1.012),(1.162,.896),(1.334,.573),(1.196,.326),(.837,.344),(.716,.521),(.859,.683),(1.017,.647)])
        ripple(q,.107,'dragonJade',(0,-1,0),.486,FOIL,0,False,5)
        q=line([(-2.089,.293),(-2.054,.492),(-1.767,.543),(-1.323,.518),(-.893,.843),(-.57,1.041),(-.169,1.047),(-.03,.772)])
        taper(q,.047,HORN,6,5)
        q=line([(-1.661,.179),(-1.182,.213),(-.859,.503),(-.651,.608),(-.493,.48)])
        taper(q,.034,FOIL,6,5)
        q=line([(1.311,.601),(1.716,.741),(2.038,.633),(2.244,.551)])
        taper(q,.041,HORN,6,6)
        for X,Z,R in [(-.186,.81,.063),(.987,.647,.047),(-1.529,.31,.051)]:
            cabochon((X*side,-.026,Z),R,R,'coral','chased',9)

def silk_disk():
    # 中心仍用原有仙人乘鹤灯画。圆屏绷在木圈上，以两道绳纹和莲瓣压边。
    with at(T(0,-1.479,19.843)):
        r=3.779
        for m,dist,r0,w in [('lacquer',-.044,1.,.084),('chased',-.102,.98,.044),('dragonLacquer',-.143,.948,.029),('leaf',-.162,.924,.015)]:
            ring((0,dist,0),r*r0,r*w,m,'xz',114,11)
        for k in (-1,1):
            path=[]
            for t in samples(432):
                a=tau*t;u=r*(1.019+.012*k*sin(53*a))
                path.append((u*cos(a),-.291+.042*k*cos(53*a),u*sin(a)))
            tube(path,.047,FOIL if k>0 else 'chased',6)
        for n in range(72):
            with at(Ry(n*tau/72)):
                if n%2==1:
                    cabochon((0,-.273,3.652),.083,.096,'coral' if n%4==1 else 'kingfisher','chased',9)
                else:
                    ball((0,-.274,3.651),.066,'ricePearl',9,6)
        # 三角扇布置 UV，让纹样在边缘不被折成直角。
        rows=[]
        for h in samples(14):
            row=[]
            for u in samples(129):
                q=h*.949*r
                row.append((max(q,.0001)*cos(tau*u),-.066*r+.048*h*h,max(q,.0001)*sin(tau*u)))
            rows.append(row)
        paint=medallion(0)
        grid(rows,'fresco',lambda u,v:paint(.5+.499*v*cos(tau*u),.5+.499*v*sin(tau*u)),flip=True)

def border_flame(t):
    with at(T(0,0,3.674)):
        for k in (-1,1):
            with at(T(.073*k,0,.072)@Ry(k*.326)):
                petal(.122,.664,.138,RED if t%2 else SEA,HORN,sides=6,steps=6)
        body=petal(.244,.981,.244,HORN if t%2==0 else FOIL,'leaf',sides=8,steps=11)
        for k in (0,-1):
            taper([row[k] for row in body],.022,'chased',5,1)
        with at(T(0,-.09,.084)):
            petal(.151,.671,.187,FIN,'chased',medallion(2),sides=6,steps=7)
        cabochon((0,-.244,.479),.113,.129,'wickGold','chased',10)
