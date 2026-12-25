"""灯彩的竹骨、纸衣与金木附件。以各灯肚半径为单位，按同一副放样线制作四种精度。"""
import mesh as core
from icon_forms import *
from eave_fittings import ring as closed_ring
from math import floor

TINT=('paperRed','paperIvory','paperOrange','paperPeacock','paperWhite','paperPink')
PROFILES=(
    ((-1,.4),(-.87,.68),(-.61,.88),(-.34,.973),(0,1),(.34,.973),(.61,.88),(.87,.68),(1,.4)),
    ((-1.25,.64),(-1.02,.93),(.89,.93),(1.09,.74),(1.23,.61)),
    ((-1,.52),(-.76,.84),(-.49,.99),(.49,.99),(.76,.84),(1,.52)),
    ((-1,.209),(-.9,.64),(-.65,.93),(-.41,1),(.28,1.06),(.86,.59),(1,.216)))
GOLD='chased'
SHADE='brassShadow'
EDGE='leaf'
GEM='kingfisher'
def vxy(a,r,z):return V((r*cos(a),r*sin(a),z))
def spool(z1,z2,r,mat,sides=36,bevel=.012,phase=0):
    d=min(bevel,(z2-z1)*.354)
    profile=[(z1,r-d),(z1+d*.29,r-d*.29),(z1+d,r),(z2-d,r),(z2-d*.29,r-d*.29),(z2,r-d)]
    shell([[vxy(tau*k/sides+phase,b,h) for k in range(sides)] for h,b in profile],mat,uvbox(0,0,4,.25))

def plaited_drop(length,width,level,side=False,seed=0,thread='silk'):
    """依次穿过挂环、绳珠、笼头、捆线和下垂的散丝。侧穗按相同比例缩短。"""
    with at(S(width/.131,width/.131,length)):
        if level==0:
            rod((0,0,-.058),(0,0,-.94),.049,thread,5,.112)
            return
        if level==1:
            lathe((0,0,0),[(-.981,.111),(-.452,.068),(-.341,.056),(-.222,.078),(-.149,.031),(-.022,.035)],thread,7)
            rod((0,0,-.337),(0,0,-.249),.071,GOLD,7)
            rod((0,0,-.195),(0,0,0),.044,SHADE,6)
            return
        high=level==3
        n=(20 if side else 30) if high else 9
        if high:
            for i in range(2):
                closed_ring((0,0,-.026-.059*i),.043,.0097,GOLD,'xz' if i else 'yz',n,8)
        else:rod((0,0,0),(0,0,-.16),.019,SHADE,7)
        rod((0,0,-.101),(0,0,-.322),.022,'silk',8)
        for z,r,h,ma in [(-.122,.043,.027,'oldgold'),(-.166,.066,.064,GEM),(-.217,.049,.026,EDGE)]:
            ball((0,0,z),(r,r,h),ma,n,12 if high else 4)
        lathe((0,0,0),[(-.36,.058),(-.316,.054),(-.302,.073),(-.279,.076),(-.252,.069),(-.226,.032)],thread,n)
        if high:
            for s in (-1,1):
                closed_ring((0,0,-.166+s*.044),.048,.0056,GOLD,'xy',n,6)
                for k in range(6):
                    a=tau*k/6
                    wick([vxy(a+.17*sin(pi*t),.046+.014*t,-.166+s*(.046-.02*t)) for t in samples(5)],
                        .0035,EDGE,5,1,.33)
            for j in range(7 if not side else 4):
                a=j*tau/(7 if not side else 4)
                tube([vxy(a+1.77*t,.038+.038*sin(t*pi*.64),-.227-.079*t) for t in samples(6)],.009,'claret' if j%2 else 'ginger',5)
            for i in range(5):
                ring((0,0,-.307-.011*i),.058+.009*abs(i-2)*.5,.007,GOLD if i in (0,4) else 'claret','xy',n,5)
        else:rod((0,0,-.36),(0,0,-.31),.066,GOLD,n)
        lathe((0,0,0),[(-.939,.081),(-.779,.078),(-.529,.065),(-.365,.042),(-.339,.048)],'claret',n)
        count=(64 if side else 143) if high else (7 if side else 12)
        # 每股各有自己的捻度与收尾长度，内层穿插，外层疏落。
        for j in range(count):
            a=tau*j/count+seed
            phase=j*2.387+seed*11
            zlen=.62+.049*sin(phase)+.021*cos(phase*3.722)
            outer=.113+.018*sin(phase*1.71) if j%3 else .098+.012*sin(phase*2.36)
            if high and j%19==0:outer+=.025;zlen+=.043
            def tip(t):
                angle=a+.11*t+.066*sin(t*pi+phase)*t*t
                r=mix(.046,outer,t**.65)+.0041*sin(t*8.72+phase)+.015*t**5*cos(phase)
                return vxy(angle,r,-.35-t*zlen)+V((.019*cos(seed+phase*.053),-.028*sin(seed+.14*phase),0))*t*t
            m=GOLD if j%13==1 else 'ginger' if j%11==0 else thread if j%4 else 'claret'
            tube([tip(t) for t in samples(11 if high else 3)],lambda t:(.0053 if high and not side else .0071 if high else .019)*(1.-.78*t**9),m,5 if high else 4,uvbox(0,0,.18,1.5))

def finial(r,top,level,style,seat=False):
    h=1 if top else -1
    if level<2:
        n=(8 if style==2 else 6 if style==1 else 12) if level==0 else 20
        lathe((0,0,0),[(-.063,r*.97),(-.034,r*1.088),(.058,r*1.08),(.107,r*.893),(.111,.018)],'lacquer',n)
        if seat and top:ball((0,0,.164),(.083,.083,.096),'oldgold',8,4)
        if level==1:
            for z in (-.039,.066):rod((0,0,z),(0,0,z+.033),r*1.117,GOLD,n,caps=False)
            if top and not seat:
                ring((0,0,.161),.073,.017,'oldgold','xz',10,4)
                rod((0,0,.219),(0,0,.408),.023,'twine',5)
        else:
            rod((0,0,.021),(0,0,.085),r*1.103,'oldgold',n,caps=False)
            if top and not seat:rod((0,0,.076),(0,0,.406),.03,'twine',4)
        return
    rich=level==3
    n=72 if rich else 20
    lathe((0,0,0),[(-.073,r*.86),(-.046,r*1.073),(-.028,r*1.083),(.044,r*1.078),(.087,r*1.03),(.122,r*.79),(.124,.047)],'lacquer',n)
    for z,s,d,m in [(-.051,1.087,.017,'oldgold'),(.056,1.073,.02,GOLD),(.1,.932,.011,EDGE)]:
        closed_ring((0,0,z),r*s,d,m,'xy',n,8 if rich else 4)
    if rich:
        spool(-.026,.044,r*1.088,'carmine',n)
        for k in range(24):
            a=(k+.5)*tau/24
            with at(Rz(a)):
                ball((r*1.079,0,.009),(.021,.021,.022),GOLD if k%2 else GEM,12,8)
                if not k%2:
                    tube([vxy(tau*(t*2-1)/24,r*1.087,.009+.026*sin(tau*t)) for t in samples(12)],.006,EDGE,5)
                    ang=pi/12
                    lathe_rows=[]
                    for v in samples(7):
                        lathe_rows.append([vxy(ang*(u-.5)*(.074+.819*sin(pi*v)**.58),r*(.253+.649*v),.124+.034*sin(v*pi)*(.58+.42*cos(2*pi*u))) for u in samples(6)])
                    grid(lathe_rows,'oldgold',flip=True)
                    tube([row[3] for row in lathe_rows],.006,EDGE,5)
    lathe((0,0,0),[(.108,.148),(.126,.163),(.142,.148),(.153,.112),(.161,.081),(.179,.063),(.18,.003)],'oldgold',n//2)
    if seat:
        if top:
            lathe((0,0,0),[(.169,.068),(.174,.085),(.189,.081),(.197,.059),(.261,.046),(.272,.002)],GOLD,18)
            ball((0,0,.25),(.074,.074,.092),'coral',18 if rich else 9,11 if rich else 5)
            if rich:
                for j in range(8):
                    a=tau*j/8
                    tube([vxy(a,.058+.024*sin(t*pi),.169+.079*t) for t in samples(9)],lambda t:.01*(1.-.68*t),EDGE,6)
        return
    if top:
        closed_ring((0,0,.222),.082,.015,GOLD,'xz',44 if rich else 12,10 if rich else 4)
        if rich:
            closed_ring((0,0,.329),.062,.012,'oldgold','yz',36,9)
            for i in range(2):
                tube([((.082+.014*cos(10*t*tau+i*pi))*cos(t*tau),.014*sin(10*t*tau+i*pi),
                    .222+(.082+.014*cos(10*t*tau+i*pi))*sin(t*tau)) for t in samples(120)],.0037,EDGE,5)
            for j in range(3):ring((0,0,.384+j*.012),.027,.007,'twine','xy',12,5)
        else:rod((0,0,.278),(0,0,.41),.023,'twine',6)
    else:ring((0,0,.159),.068,.011,GOLD,'xy',n//2,5)

class Shade:
    def __init__(self,style,kind,level,seat=False):
        self.seat=seat
        self.style=style;self.kind=kind;self.level=level
        self.circular=style not in (1,2)
        self.sides=(20,6,8,16)[style]
        self.phase=pi/self.sides-pi/2
        self.profile=PROFILES[style]
        self.low=self.profile[0][0];self.high=self.profile[-1][0]
        self.top=[self.low,self.high]
    def surface(self,i,u,z,pad=0):
        a=self.phase+tau*i/self.sides
        step=tau/self.sides
        if self.circular:
            rad=interp(self.profile,z)[0]
            tuck=.0113*sin(pi*u)**2
            ripple=.0026*sin(22*pi*z+.42*cos(tau*u))
            return vxy(a+step*u,rad+pad+tuck+ripple,z)
        j=next((j for j,p in enumerate(self.profile[1:]) if z<p[0]),len(self.profile)-2)
        b,c=self.profile[j:j+2]
        v=(z-b[0])/(c[0]-b[0])
        rad=mix(b[1],c[1],v)
        swelling=(.018+.0027*sin(33*z+u))*sin(pi*clamp(v))*sin(u*pi)
        return vxy(a,rad,z).lerp(vxy(a+step,rad,z),u)+vxy(a+.5*step,swelling+pad,0)
    def paper(self):
        level=self.level
        length=self.sides
        panels=2 if self.circular else length
        cnt=length//panels
        x=((int(cnt*.6),cnt,cnt*2,cnt*5) if self.circular else (1,2,4,10))[level]
        sections=[]
        for a,b in zip(self.profile,self.profile[1:]):
            k=(1,1,3,8)[level] if self.circular else (1,2,4,11)[level]
            if self.style==1 and b[0]-a[0]>1.5:k*=2
            sections.extend(mix(a[0],b[0],i/k) for i in range(k))
        sections.append(self.high)
        for piece in range(panels):
            rows=[]
            for z in sections:
                line=[]
                for i in range(x+1):
                    s=i*cnt/x
                    j=min(cnt-1,floor(s))
                    line.append(self.surface(piece*cnt+j,s-j,z))
                rows.append(line)
            # 纸上画幅接续到竹骨内侧，让跨档切换时的绢本图案保持同向。
            art=medallion((piece+self.style+1)%2)
            def ink(u,v):
                z=sections[round(v*(len(sections)-1))]
                w=(z-self.low)/(self.high-self.low)
                return art(u,w)
            grid(rows,TINT[self.kind],ink,sm=self.circular or level>=2)
    def ribbing(self):
        level=self.level
        if level==0:return
        hi=level==3
        if self.circular:
            for i in range(self.sides):
                if level==1 and i%2:continue
                n=(0,7,12,37)[level]
                points=[self.surface(i,0,mix(self.low,self.high,t),.004) for t in samples(n)]
                if level==1:
                    grid([[p,p+vxy(self.phase+tau*i/self.sides+pi/2,.021,0)] for p in points],'oldgold')
                else:
                    section(points,.011 if hi else .014,.009,lambda f:points[round(f*n)]-V((0,0,mix(self.low,self.high,f))),'oldgold',6 if hi else 4)
                if hi:
                    # 金线斜缠过竹肋。正反两侧均能读出边线。
                    for s in (-1,1):
                        tube([self.surface(i,.037*s,mix(self.low,self.high,t),.0057) for t in samples(29)],.0034,'warmgold',4)
            for z in (-.701,.701):
                for delta,r,mat in ([(0,.016,GOLD),(.039,.007,SHADE),(-.039,.006,EDGE)] if hi else [(0,.017,GOLD)]):
                    count=(1,20,40,100)[level]
                    tube([self.surface(floor(a),a%1,z+delta,.009) for a in (u*self.sides for u in samples(count))],r,mat,7 if hi else 4)
            if hi:
                for i in range(self.sides):
                    for d in (-1,1):
                        point_at=lambda u,v:self.surface(i,u,d*(.708+.239*v),.012)
                        for s in (-1,1):
                            trim([point_at(.5+s*u,v) for u,v in [(0,.143),(.338,.208),(.407,.55),(.185,.764),(0,.921)]],.0081,GOLD,5,4)
                            trim([point_at(.5+s*u,v) for u,v in [(0,.192),(.201,.317),(.167,.558),(.041,.597),(0,.443)]],.005,EDGE,5,3)
                        ball(point_at(.5,.246),.016,GEM if i%2==0 else 'coral',8,5)
                        # 灯肩两道压线之间做联珠和分岔的蔓纹，中央绢画仍完整留出。
                        for u in [.26,.5,.74]:
                            ball(self.surface(i,u,d*.697,.023),.0086,EDGE,7,5)
                        if (i+d)%2==1:
                            def thread(x,t):return self.surface(i,x,d*(.669-.113*t),.011)
                            for sign in [-1,1]:
                                trim([thread(.5+sign*u,v) for u,v in [(0,.0),(.152,.08),(.195,.27),(.114,.458),(.063,.225),(.15,.218)]],.0048,GOLD,5,3)
                                trim([thread(.5+sign*u,v) for u,v in [(0,.08),(.056,.492),(.05,.715),(0,.965)]],.0042,EDGE,5,3)
                            ball(thread(.5,.846),.0115,'coral' if d<0 else GEM,9,6)
                for i in range(17):
                    z=mix(-.635,.635,i/16)
                    ring((0,0,z),interp(self.profile,z)[0]-.009,.007,'bamboo','xy',60,4)
            return
        for i in range(self.sides):
            a=self.phase+i*tau/self.sides
            rib=lambda pad:[vxy(a,r+pad,z) for z,r in self.profile]
            tube(rib(.009),.041,'carmine',9 if hi else 5)
            if level>=2:
                tube(rib(.046),.011,GOLD,6)
                if hi:
                    for side in (-1,1):
                        tube([c+vxy(a+side*pi/2,.031,0) for c in rib(.026)],.0064,'oldgold',5)
            for j,(z,r) in enumerate(self.profile[1:-1]):
                pt=lambda t,p:vxy(a,r+p,z).lerp(vxy(a+tau/self.sides,r+p,z),t)
                rod(pt(0,.012),pt(1,.012),.037,'oldgold' if level<2 else 'carmine',8 if hi else 5,caps=False)
                if level>=2:
                    rod(pt(0,.052),pt(1,.052),.012,GOLD,7 if hi else 4,caps=False)
                    ball(pt(0,.023),.058,GOLD,10 if hi else 6,6 if hi else 3)
                if hi:
                    for d in (-1,1):
                        v=V((0,0,d*.031))
                        rod(pt(0,.037)+v,pt(1,.037)+v,.008,'chased',6,caps=False)
                    with at(Rz(a+pi/2)):
                        cabochon((0,-r-.074,z),.039,.043,GEM,'oldgold',20)
            if level<2:continue
            for d in (-1,1):
                z=self.profile[1 if d==-1 else -2][0] if self.style==1 else self.profile[2 if d==-1 else -3][0]
                # 角花不遮住画心，曲线在角柱上回折，并沿灯衣倾斜的肩面贴合。
                def panel(u,v):return self.surface(i,u,z-d*v,.035)
                for side in (-1,1):
                    f=lambda u,v:panel(u if side<0 else 1-u,v)
                    path=[f(x,y) for x,y in ((.015,.279),(.116,.279),(.119,.168),(.263,.168),(.264,.075),(.317,.031))]
                    tube(path,.013, 'oldgold',6 if hi else 4)
                    if hi:
                        trim([f(x,y) for x,y in ((.002,.367),(.089,.329),(.207,.219),(.271,.24),(.278,.306),(.232,.315),(.211,.274))],.009,GOLD,6,4)
                        trim([f(x,y) for x,y in ((.176,.026),(.165,.081),(.081,.178),(.064,.134),(.076,.098),(.103,.112))],.008,EDGE,5,4)
                        ball(f(.116,.278),.019,GEM,8,5)
                        ball(f(.286,.171),.014,'ricePearl',8,5)
                if hi:
                    for s in (-1,1):
                        trim([panel(.5+s*x,y) for x,y in ((0,.207),(.051,.15),(.12,.134),(.091,.086),(.041,.079),(0,.029))],.011,GOLD,6,3)
                        trim([panel(.5+s*x,y) for x,y in ((0,.21),(.048,.202),(.133,.216),(.197,.151),(.141,.063))],.006,EDGE,5,4)
                    ball(panel(.5,.115),(.041,.041,.054),'coral' if d<0 else GEM,20,12)
                    for arc in (-1,1):
                        trim([panel(.5+arc*x,y)+V((0,0,.0017*d)) for x,y in [(0,.167),(.029,.15),(.048,.111),(.027,.08),(0,.065)]],.0053,EDGE,6,4)
                    for k in range(7):
                        ball(panel(.125+.125*k,.052),.012,EDGE,7,4)
                    # 肩面用掐丝卷叶衔接回纹。相邻两片沿棱线镜像收口。
                    shoulder=self.profile[1 if d<0 else -2][0]
                    def curl(u,v):
                        return self.surface(i,u,mix(shoulder,self.top[(d+1)//2],v),.032)
                    for sign in (-1,1):
                        trim([curl(.5+sign*x,y) for x,y in [(0,.665),(.121,.418),(.253,.296),(.326,.518),(.254,.664),(.204,.511),(.254,.455)]],.0077,EDGE,6,4)
                        trim([curl(.5+sign*x,y) for x,y in [(0,.813),(.057,.499),(.029,.231),(0,.182)]],.006,'chased',5,4)
                        ball(curl(.5+sign*.369,.401),.014,'ricePearl',8,5)
                    ball(curl(.5,.487),.018,'coral' if d<0 else GEM,9,6)
                    for j in range(2):
                        shoulder=self.profile[1 if d<0 else -2][0]
                        line=[self.surface(i,u,mix(shoulder,self.top[(d+1)//2],.31+.37*j+.12*cos(4*pi*u)),.024) for u in samples(24)]
                        tube(line,.0086,'oldgold' if j else GOLD,6)
        if level>=2:
            if self.seat:return
            for i in range(self.sides):
                z,r=self.profile[1]
                start=vxy(self.phase+tau*i/self.sides,r+.012,z-.021)
                end=vxy(self.phase+tau*(i+1)/self.sides,r+.012,z-.021)
                # 悬链在灯肚外留出距离，最低点随跨距收放。
                path=[start.lerp(end,u)-V((0,0,4*u*(1-u)*(.216 if self.style==1 else .174))) for u in samples(16 if hi else 6)]
                tube(path,.0071,GOLD,5)
                if hi:
                    strand(path,9,lambda t:.014+.013*(.5+.5*cos(8*pi*t)),lambda j:GEM if j%4==0 else 'ricePearl','',14,9,.087,.913)
                    pendant=path[len(path)//2]
                    pearl_drop(pendant,.12,.034,'coral',24)
                    with at(T(*pendant)):
                        for k in range(6):
                            wick([vxy(k*tau/6+.142*sin(t*pi),.015+.0228*t**.724,-.021-.054*t) for t in samples(7)],
                                .0036,GOLD,5,1,.21)
                        closed_ring((0,0,-.045),.028,.0028,EDGE,'xy',20,6)
                if self.style==1 and i%2==0:
                    with at(T(*start)):
                        plaited_drop(.567,.068,level,True,i+.63)
    def build(self):
        self.paper();self.ribbing()
        for top in (False,True):
            z,r=self.profile[-1 if top else 0]
            with at(T(0,0,z)@Rx(0 if top else pi)):
                finial(r,top,self.level,self.style,self.seat)
        if self.seat:
            # 座灯的莲座一并进入每色共享网格，位置、转角、分档始终与灯身一致。
            if self.level>=2:
                from lantern_install import lotus_seat
                lotus_seat((0,0,0),1,self.style,self.level==3)
            else:
                with at(T(0,0,self.low)):
                    lathe((0,0,0),[(-.446,.107),(-.264,.276),(-.139,.724),(-.082,.762),(-.083,.243)],SHADE,8 if self.level==0 else 16)
                    if self.level==1:ring((0,0,-.119),.747,.031,GOLD,'xy',16,4)
            return
        with at(T(0,0,self.low-(.181 if self.level>=2 else .107))):
            plaited_drop(.893,.131,self.level,False,.817*self.style)
def make(style,kind,level,seat=False):Shade(style,kind,level,seat).build()
