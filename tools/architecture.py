"""彩楼、攒尖顶、挑檐、悬灯与栏杆。"""
from mesh import *
import lantern_install as fitting
import mesh as core
import song_joinery as joinery
from random import random as rnd, uniform as rand, choice, randint

sign=joinery.nameboard
def rail(a,b,h=1.,step=1.45,rich=True):
    a=V(a);b=V(b);z=V((0,0,h))
    n=max(1,round((b-a).length/step))
    for dy,w,m in [(.16,.12,'carmine'),(.72,.08,'vermilion'),(.9,.115,'vermilion'),(.97,.037,'gold')]:
        beam(a+z*dy,b+z*dy,w*h,w*h,m)
    for i in range(n+1):
        p=a.lerp(b,i/n)
        close=rich and core.mesh.n in ('Gates','InnerRoofs','GateDepth','CentralTribune','JadePavilion','Skeleton')
        joinery.block(p+.55*z,(.15*h,.15*h,1.1*h),'vermilion',.008,close)
        joinery.block(p+z*1.08,(.22*h,.22*h,.09*h),'oldgold',.009,close)
        if rich:
            if close:
                with at(T(*p)@S(h)):
                    lathe((0,0,0),[(1.118,.058),(1.128,.097),(1.172,.103),(1.209,.087),(1.261,.049),(1.327,.002)],'oldgold',22)
                    ring((0,0,1.131),.098,.008,'chased','xy',22,6)
                    joinery.block((0,0,.196),(.166,.166,.091),'darkBrass',.008)
                    for delta in (.603,.841,1.007):
                        joinery.block((0,0,delta),(.161,.161,.017),'oldgold',.004)
            else:ball(p+z*1.19,(.104*h,.104*h,.14*h),'gold',12,6)
        if i==n:continue
        q=a.lerp(b,(i+1)/n)
        if rich:
            for k in range(1,5):box(p.lerp(q,k/5)+z*.44,(.054*h,.054*h,.55*h),'silk')
            beam(p+z*.55,q+z*.55,.065,.065,'oldgold')
        else:
            beam(p+z*.2,q+z*.7,.065,.07,'oldgold')
            beam(p+z*.7,q+z*.2,.065,.07,'oldgold')
from eaves import roof,bracket
def pillar(x,y,z,h,r=.27,detail=True):
    # 栌斗的底平面落在柱顶承盘上，柱身不再穿过上方的交栱。
    size=clamp(.648+r*1.45,.714,1.183)
    seat=h-.608*size if detail else h
    close=core.mesh.n in ('Gates','GateDepth','CentralTribune','JadePavilion','Gallery','InnerRoofs')
    n=44 if close else 22
    rod((x,y,z),(x,y,z+seat),r,'vermilion',n,r*.901)
    with at(T(x,y,z)):joinery.capital(r,seat,close)
    if not detail:
        for t,r0,d,m in [(h-.65,1.22,.12,'oldgold'),(h-.37,1.34,.33,'teal')]:
            rod((x,y,z+t),(x,y,z+t+d),r*r0,m,16)
        return
    ring((x,y,z+.57),r,.031,'gold','xy',n,6)
    with at(T(x,y,z+seat)):
        for h0,rad,wide,m in [(-.218,.96,.022,'oldgold'),(-.19,.952,.009,'chased'),(-.124,1.02,.02,'oldgold'),(-.041,1.179,.019,'chased')]:
            ring((0,0,h0),r*rad,wide,m,'xy',n,6)
        lathe((0,0,0),[(-.146,r*.9),(-.12,r*1.021),(-.047,r*1.176),(-.02,r*1.182),(-.013,r*.945)],'teal',n)
        # 八面莲瓣箍套在承盘内沿，金钉顺柱头周向分布。
        for j in range(12):
            a=tau*j/12
            v=V((cos(a),sin(a),0))
            t=V((-v.y,v.x,0))
            p=v*(r*1.102)+V((0,0,-.084))
            ball(p,.014,'chased',8,5)
            for sign in (-1,1):
                rod(p,v*r*1.18+t*sign*r*.222+V((0,0,-.043)),.006,'oldgold',5)
        box((0,0,-.013),(max(.449*size,r*1.78),max(.449*size,r*1.78),.062),'carmine')
        box((0,0,.014),(max(.456*size,r*1.81),max(.456*size,r*1.81),.02),'oldgold')
    bracket(x,y,z+h,r)
screen=joinery.fenestration
def pavilion(x,y,z,w,d,h,stories=1,detail=1,hip=.32,facade=True,corners=True):
    with at(T(x,y,z)):
        for level in range(stories):
            s=.81**level
            ww=w*s;dd=d*s;hh=h*s
            with at(T(0,0,0)):
                box((0,0,.06),(ww+.48,dd+.5,.36),'carmine')
                box((0,0,.29),(ww+.65,dd+.6,.085),'oldgold')
                if facade:
                    for a in (0,pi,pi*.5,-pi*.5):
                        with at(Rz(a)):
                            r,t=(ww,dd) if a==0 or a==pi else (dd,ww)
                            screen(0,-t*.425,.31,r*.84,hh-.64,max(3,round(r/.95)),detail=detail>0)
                for i in (-1,1):
                    for j in (-1,1):
                        pillar(i*ww/2,j*dd/2,.2,hh-.2,max(.14,min(.32,ww/27)),True)
                    if ww>7 and facade:
                        for j in (-1,1):pillar(i*ww/6,j*dd/2,.2,hh-.2,.19,True)
                # 阑额、普拍枋和承檐枋分层跨接柱头，明间露出承托转折。
                box((0,0,hh-.212),(ww-.271,dd-.268,.168),'beam',uvbox(0,0,ww*.263,dd*.243))
                for orientation in range(4):
                    width,depth=(ww,dd) if orientation%2==0 else (dd,ww)
                    with at(Rz(orientation*pi/2)@T(0,-depth/2,hh)):
                        for z1,y1,h1,w1,ma in [(0,.04,.107,.257,'teal'),(.063,.041,.036,.291,'gold'),(-.487,.071,.137,.214,'carmine'),(-.543,.081,.055,.258,'oldgold'),(-.404,.051,.074,.252,'jade')]:
                            box((0,y1,z1),(width+.258,w1,h1),ma,uvbox(0,0,width*.23,h1*.581))
                        for z1 in (-.443,-.511):
                            rod((-width*.5,-.059,z1),(width*.5,-.059,z1),.0124,'chased',7)
                        for j in range(max(0,round(width/3)-1)):
                            xp=width*((j+1)/round(width/3)-.5)
                            if orientation%2 or width<=7 or abs(abs(xp)-width/6)>1.244:
                                bracket(xp,-.024,-.021,.143,.87)
                if corners:
                    for a in (-1,1):
                        for b in (-1,1):
                            v=V((a*(ww*.5+.56),b*(dd*.5+.55),hh-.9))
                            radius=max(.24,min(.576,ww*.043))
                            fitting.join(v,radius,level%2,(v.x,v.y,hh+.171))
                            lamp(v,radius,level%2,1 if a*b>0 else 0)
                roof(0,0,hh+.39,ww*1.32+1,dd*1.37+1,max(1.25,hh*.53),detail,hip)
                if detail>0 and facade:
                    rail((-ww*.57,-dd*.59,.22),(ww*.57,-dd*.59,.22),min(.83,hh*.24),1.28,detail==2)
            if level<stories-1:
                joinery.tie_columns(ww,dd,hh,hh*1.43,detail>0)
                with at(T(0,0,hh*1.43)):
                    pavilion(0,0,0,ww*.81,dd*.81,hh*.83,stories-level-1,detail,hip,facade,corners)
                break
def swag(a,b,drop,w=.4,ma='silk',count=0):
    ps=[lerp(a,b,t/24)-V((0,0,drop*sin(pi*t/24)**.9)) for t in range(25)]
    grid([[p+V((0,-sin(pi*k/4)*.065,.25*w*k)) for p in ps] for k in range(5)],ma,uvbox(0,0,2,.8))
    for dz in [0,w]:tube([p+V((0,-.022,dz)) for p in ps],.025,'gold',5)
    if count:
        for j in range(1,count+1):
            p=ps[round(j/(count+1)*24)]
            fitting.join(p-V((0,0,.39)),.19,1 if j%2 else 0,p)
            lamp(p-V((0,0,.39)),.19,1 if j%2 else 0,j%2)
def hanging(a,b,sag,n,r=.3,kind=0,style=0):
    def track(t):return lerp(a,b,t)-V((0,0,4*sag*t*(1-t)))
    tube([track(t/24) for t in range(25)],max(.016,r*.065),'twine',5)
    for i in range(n):
        t=(i+.5)/n;p=track(t);h=rand(.6,1.35)*r
        rad=r*rand(.9,1.12)
        form=i%2 if style==-1 else style
        c=p-V((0,0,h+r*1.1))
        fitting.join(c,rad,form,p)
        lamp(c,rad,form,i%3 if kind==-1 else kind)
def stand_lamp(x,y,h=3.1,r=.41):
    with at(T(x,y,0)):
        joinery.knotted_post(h,r)
        lamp((0,0,h+r*1.42),r,1,1,seat=True)
        for s in (-1,1):
            # 牙撑从柱头挑出，在莲座下缘回卷。顶部位于灯衣收分曲线之外。
            with at(T(0,0,h)@S(r)):
                scroll=curve([(0,0,-.84),(.383*s,0,-.712),(.749*s,0,-.355),(.923*s,0,-.171),(.908*s,0,-.031),(.792*s,0,-.009),(.748*s,0,-.113),(.825*s,0,-.168),(.846*s,0,-.113)],5)
                tube(scroll,lambda t:.059-.038*t,'oldgold',9)
                for d in (-1,1):
                    tube([pt+V((0,d*(.057-.038*j/(len(scroll)-1)),0)) for j,pt in enumerate(scroll)],.009,'chased',5)
                tube(curve([(.27*s,0,-.668),(.632*s,0,-.447),(.655*s,0,-.157),(.626*s,0,-.007)],4),.024,'chased',7)
                ball((.821*s,-.006,-.108),.043,'kingfisher',10,6)
        for z,w in [(-.427,.152),(-.929,.168)]:
            ring((0,0,h+z*r),w,.012,'chased','xy',21,5)
        light((0,-.1,h+.16),0,105,1.35,False)
def stair(w,n,h,d):
    for i in range(n):
        ht=h*(n-i)/n
        box((0,-(i+.5)*d/n,.5*ht),(w,d/n,ht),'stone')
        box((0,-(i+1)*d/n,ht-.045),(w+.025,.083,.09),'pale')
    for s in (-1,1):
        x=s*(w/2+.18)
        beam((x,-d,.12),(x,0,h+.12),.4,.38,'pale')
        rail((x,-d,.29),(x,0,h+.29),.85,1.4,False)

