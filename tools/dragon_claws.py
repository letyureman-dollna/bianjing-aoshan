"""草龙的腕、掌与四枚钩爪。云肩压腕，趾甲下的金托随指骨转折。"""
from dragon_ridges import *

def talon(p0,p1,p2,p3,rad):
    # 用一条连续的三次曲线控制角质层。尖端避开正对观者的方向。
    path=[p0*(1-u)**3+3*p1*u*(1-u)**2+3*p2*u*u*(1-u)+p3*u**3 for u in samples(24)]
    rings=[]
    n=28
    up=V((0,-1,.081))
    for j,c in enumerate(path):
        u=j/(len(path)-1)
        axis=unit(path[min(j+1,len(path)-1)]-path[max(j-1,0)])
        a=unit(up.cross(axis));up=axis.cross(a)
        radius=rad*(.007+(1-u)**.91*(1+.154*sin(2*pi*u)+.066*exp(-((u-.18)/.071)**2)))
        def pt(x):
            h=(1-.065*cos(4*x)+.071*cos(2*x+.31))
            return c+radius*h*(a*.906*cos(x)+up*1.133*sin(x))
        rings.append([pt(tau*i/n) for i in range(n)])
    shell(rings[:5],FOIL)
    shell(rings[4:],TUSK)
    for j in [2,4,6]:
        edge(rings[j]+rings[j][:1],(.0108 if j==4 else .0047)*rad/.1,'leaf' if j==4 else RUST,6)
    for a in (3,6):
        taper([ring[a] for ring in rings[4:21]],.0037,FOIL,5,1)

def shingles(body,a,b,start,end,count,arc,kind,thin=False):
    axis=unit(b-a)
    towards=V((0,-1,0))
    w=unit(towards.cross(axis))
    outward=axis.cross(w)
    for k in range(count):
        rows=[]
        for t in samples(4):
            row=[]
            for v in samples(8 if thin else 12):
                x=2*v-1
                phi=arc*x
                param=k+.99*t-.51*x*x*t+.162*x*x
                corePoint=a.lerp(b,mix(start,end,param/count))
                normal=outward*cos(phi)+w*sin(phi)
                offset=(.013+.017*t+.024*sin(pi*t)*cos(x*1.539))*(.373 if thin else .872)
                row.append(body.reach(corePoint,normal,offset))
            rows.append(row)
        grid(rows,TILE,medallion((k+kind)%2),flip=True)
        edge(rows[-1],.0051 if thin else .0096,FOIL,5)
        if not thin:
            for side in (0,-1):
                edge([row[side] for row in rows],.0072,'leaf',5)

def foot(d,variant,blue):
    t=1 if variant<2 else -1
    sweep=[-.09,.267,-.41,.35][variant]
    endx=[-.128,-.271,.357,-.297][variant]
    def pt(x,y,z):return V((d*x,y,z))
    shoulder=pt(0,-.766,-.221)
    elbow=pt(t*.713,-1.186,-.75+sweep)
    wrist=pt(endx,-1.52,-1.457+sweep*.58)
    palm=wrist+pt(-.206*t,-.141,-.226)
    clay=Clay(.021)
    clay.oval(shoulder,(.435,.379,.414),.158)
    clay.bone(shoulder,elbow,.356,.231,.156)
    clay.bone(elbow,wrist,.257,.166,.142)
    clay.oval(elbow,(.286,.213,.242),.098)
    clay.bone(wrist,palm,.164,.219,.114)
    clay.oval(palm,(.294,.145,.235),.107)
    nails=[]
    for j in range(-1,2):
        fan=j*(1+.055*variant)
        f=1-.131*abs(j)
        tip=palm+pt(fan*.636-.187*t,-.229-.082*cos(j*2.11),-.723*f+.156*j*t)
        toe=palm+pt(j*.158,-.044,-.162+.05*t*j)
        knuckle=toe.lerp(tip,.489)+pt(.071*j,-.063,-.092)
        clay.bone(toe,knuckle,.121,.088,.054)
        clay.bone(knuckle,tip,.096,.078,.047)
        clay.oval(knuckle,(.111,.107,.105),.035)
        clay.oval(tip,(.105,.101,.109),.026)
        # 三趾在观察平面内各自转向，避免中指和无名指的钩尖重叠。
        if j==1:
            a=tip+pt(.391,-.098,.047)
            b=tip+pt(.419,-.344,.279)
            c=tip+pt(.152,-.384,.311)
        if j==-1:
            a=tip+pt(-.249,-.139,-.283)
            b=tip+pt(-.19,-.393,-.397)
            c=tip+pt(.119,-.43,-.253)
        if j==0:
            a=tip+pt(-.073*t,-.101,-.417)
            b=tip+pt(.201*t,-.447,-.551)
            c=tip+pt(.341*t,-.489,-.21)
        nails.append(([tip.lerp(knuckle,.091),a,b,c],toe,knuckle,tip))
    toe=palm+pt(.142*t,-.019,.023)
    knuckle=palm+pt(.601*t,-.084,.29)
    tip=palm+pt(.79*t,-.279,.174)
    clay.bone(toe,knuckle,.131,.109,.054)
    clay.bone(knuckle,tip,.111,.092,.045)
    clay.oval(tip,(.119,.115,.113),.046)
    nails.append(([tip.lerp(knuckle,.083),tip+pt(.235*t,-.12,.033),tip+pt(.288*t,-.408,-.287),tip+pt(-.049*t,-.482,-.353)],toe,knuckle,tip))
    body=ChasedSurface(clay,SEA if blue else JADE)
    front=V((0,-1,0))
    for i,(points,a,b,c) in enumerate(nails):
        talon(*points,.106 if i!=3 else .118)
        # 琉璃甲片沿掌背走到指根，两侧有立起的金边。指腹保留素胎。
        shingles(body,a,b,.15,.944,3,.969,i,True)
        shingles(body,b,c,.072,.882,3,.919,i+1,True)
        body.bezel(c.lerp(b,.121),c-b,.012,FOIL,22,.006)
        body.bezel(c.lerp(b,.034),c-b,.009,'leaf',22,.004)
        # 从趾端截面翻出包角，遮住甲根，外侧为盏状铜圈。
        axis=unit(points[1]-points[0])
        u=axis.orthogonal().normalized();v=axis.cross(u)
        band=[]
        for dz,radius in [(-.063,.099),(-.022,.120),(.014,.122),(.045,.113),(.069,.102),(.073,.072)]:
            band.append([c+axis*dz+(u*cos(phi*tau/24)+v*sin(phi*tau/24))*radius*(1.069 if i==3 else 1) for phi in range(24)])
        shell(band,FOIL)
        edge(band[1]+band[1][:1],.008,RUST,6)
        edge(band[3]+band[3][:1],.006,'leaf',6)
        body.badge(b,front,.043,.035,'coral' if i%2 else 'kingfisher','chased',12)
    for j,(a,b) in enumerate(((shoulder,elbow),(elbow,wrist))):
        shingles(body,a,b,.094 if not j else .186,.757 if not j else .731,5,1.109,j)
    body.badge(elbow+pt(.041*t,-.021,-.016),front,.112,.118,'coral','chased',19)
    for k in range(4):
        p=[elbow+pt(0,0,.098),elbow+pt(t*.175,-.152,.251-.09*k),elbow+pt(t*.418,-.247,.333-.166*k),
           elbow+pt(t*.708,-.171,.313-.236*k),elbow+pt(t*(.937-.07*k),-.148,.563-.316*k)]
        ripple(p,.113 if k<3 else .084,[FOIL,FIN,RED,HORN][k],(0,-1,0),.51,HORN,k,True,6)
    # 腕箍贴着真实轮廓，末端回收至掌背。朱漆与绞金间隔。
    for i in range(5):
        p=wrist.lerp(elbow,.12+.029*i)
        body.bezel(p,elbow-wrist,.014 if i%2 else .021,[FOIL,'leaf',RED,RUST,FOIL][i],28,.009)
    for i in range(4):
        p=shoulder+pt(-.016*t,-.261,-.063*i)
        ps=[p,p+pt(-.237*t,-.181,-.038*i),p+pt(-.483*t,-.128,-.113*i-.051),p+pt(-.777*t,-.084,-.279-.059*i)]
        ripple(ps,.117-(.009*i),[FOIL,FIN,JADE,HORN][i],(0,-1,0),.537,HORN,i,True,6)
    # 以掐丝莲瓣围住掌背的玻璃花钉，按掌面法线放置各瓣。
    c=palm+pt(.012,-.028,-.013)
    for i in range(8):
        theta=tau*i/8
        ray=pt(cos(theta),0,sin(theta));width=ray.cross(front)
        rows=[]
        for f in samples(6):
            row=[]
            for g in samples(6):
                offset=.068*sin(pi*f)**.717*(g*2-1)
                coord=c+ray*(.066+(.144+.024*(i%2))*f)+width*offset
                row.append(body.reach(coord,front,.011+.016*sin(f*pi)*sin(pi*g)))
            rows.append(row)
        grid(rows,RED if i%2 else FOIL)
        edge([p[0] for p in rows]+[p[-1] for p in rows[::-1]],.0056,'leaf',5)
        edge([p[3] for p in rows[1:]],.0044,'chased',5)
    body.badge(c,front,.113,.104,'kingfisher' if blue else 'coral','chased',24)
    for i in range(12):
        a=tau*i/12
        ball(body.reach(c+pt(.112*cos(a),0,.107*sin(a)),front,.026),.014,BEAD,8,5)
def talons(dragon):
    for k,i in enumerate((17,60,99,115)):
        t=i/len(dragon.path)
        c,d,z,f=dragon.frame(t)
        r=dragon.width(t)
        orientation=M((d*dragon.s,-f,z)).transposed().to_4x4()
        with at(T(*c)@orientation@S(r)):
            foot(dragon.s,k,dragon.s>0)
