"""辘轳与水柜。局部几何用现有短轴、拨销和提梁三处基准定位。"""
from icon_forms import *
from eave_fittings import carved_block as block, ring, rimmed_profile
import lantern_install as fitting
import mesh as core

def turned_x(c,profile,ma,n=56):
    with at(T(*c)@Ry(pi/2)):
        rimmed_profile((0,0,0),profile,ma,n)

def cap_x(x,y,z,r,d,side=1,n=28):
    with at(T(x,y,z)@Ry(side*pi/2)):
        rimmed_profile((0,0,0),[(-d*.15,r*.719),(0,r),(.16*d,r),(.34*d,.792*r),
                   (.611*d,.764*r),(.73*d,.69*r),(.941*d,.51*r),(d,.294*r),(d,.001)],'oldgold',n)
        ring((0,0,.316*d),r*.849,.056*r,'chased','xy',n,7)
        block((0,0,d),(.816*r,.153*r,.033*r),'agedIron',.0014)
def washer(c,rad,thickness,ma='oldgold',n=48):
    p=thickness
    with at(T(*c)):
        turned_x((0,0,0),[(-.5*p,.764*rad),(-.49*p,rad-.277*p),(-.254*p,rad),(.254*p,rad),(.49*p,rad-.277*p),(.5*p,.764*rad)],ma,n)
        for s in [-1,1]:
            ring((.312*p*s,0,0),rad-.067*p,.081*p,'chased','yz',n,7)

def stave(i,count):
    # 环向分片，端面与桶壁各自展纹。接缝内部仍有一层防漏的木胎。
    a=tau*(i+.16)/count
    width=pi/count-.0028
    heights=[-.565,-.555,-.533,-.474,.502,.552,.57,.578]
    def radius(z):
        return .434+(z+.565)*.0917
    outer=[(z,radius(z)+.0018*sin(3.717*i)-e) for z,e in zip(heights,[.006,.002,0,0,0,.001,.003,.008])]
    profile=outer+[(.58,.521),(.58,.483),(.576,.475),(.569,.471),(.559,.469),(.498,.464),(-.43,.388),(-.452,.386),(-.474,.386),(-.554,.395),(-.565,.41),outer[0]]
    rows=[]
    for k,(z,r) in enumerate(profile):
        row=[]
        for j,u in enumerate([-.999,-.963,-.826,-.6,-.3,0,.3,.6,.826,.963,.999]):
            w=a+u*width
            rr=r-(.003 if (j in (0,10) and k<=7) else 0)
            row.append((rr*cos(w),rr*sin(w),z))
        rows.append(row)
    # 缩小边缘倒角的纹理面积，避免木纹在上口等分拉长。
    for k0,k1,m,sy in [(0,7,'cedarCut' if i%3==1 else 'cedar',1.351),(7,11,'bamboo',.14),(11,18,'cedarCut',1.002),(18,19,'beam',.021)]:
        start=verts([p for row in rows[k0:k1+1] for p in row])
        strip=profile[k0:k1+1];length=[0.]
        for p,q in zip(strip,strip[1:]):length.append(length[-1]+math.dist(p,q))
        for v in range(k1-k0):
            for u in range(10):
                n=start+v*11+u
                uv=[(.381*i+.027*t+.012*sin(i+length[j]),.131*i+sy*length[j]/length[-1]) for t,j in [(u,v),(u+1,v),(u+1,v+1),(u,v+1)]]
                core.mesh.poly((n,n+1,n+12,n+11),m,uv,True)
    for k in [0,-1]:
        face([row[k] for row in rows[:-1]],'beam',flip=k==0)
def pail():
    n=16
    for j in range(n):stave(j,n)
    rimmed_profile((0,0,0),[(-.593,.001),(-.592,.326),(-.581,.397),(-.561,.427),(.558,.531),
             (.558,.477),(-.451,.391),(-.46,.387),(-.46,.001)],'beam',96)
    rod((0,0,-.596),(0,0,-.459),.391,'cedarCut',80)
    for j in range(-2,4):
        x=(j-.5)*.114
        y=math.sqrt(.381**2-x*x)
        for h in (-.596,-.459):rod((x,-y,h),(x,y,h),.0022,'beam',6)
    # 箍圈的折边与搭口在三个高度错开，铆钉落于板心。
    for k,h in enumerate((-.408,.016,.405)):
        rad=.495+h*.084
        profile=[(-.044,rad-.015),(-.049,rad+.003),(-.047,rad+.014),(-.041,rad+.021),(-.032,rad+.022),
                 (.03,rad+.027),(.039,rad+.026),(.046,rad+.022),(.048,rad+.009),(.043,rad-.007)]
        rimmed_profile((0,0,h),profile,'oldgold',112)
        for d in [-1,1]:
            ring((0,0,h+d*.037),rad+.024+.003*d,.0048,'chased','xy',112,7)
            ring((0,0,h+d*.023),rad+.024+.002*d,.0017,'darkBrass','xy',112,6)
        for j in range(n):
            with at(Rz(tau*(j+.16)/n)@T(rad+.023,0,h)):
                if j==(2+5*k)%n:
                    block((.004,0,0),(.024,.124,.083),'darkBrass',.005)
                    for u in [-.039,.039]:cap_x(.013,u,0,.014,.009,n=16)
                elif k!=1 or j not in (0,8):
                    cap_x(0,0,0,.012,.008,n=14)
    for s in (-1,1):
        # 提梁轴、翻桶短轴、两侧包铁。
        rod((s*.427,0,0),(s*.695,0,0),.069,'gold',44)
        washer((s*.551,0,0),.104,.034,'darkBrass',40)
        ring((s*.576,0,0),.08,.007,'chased','yz',42,7)
        rod((s*.415,-.089,-.243),(s*.921,-.089,-.243),.061,'oldgold',44)
        ring((s*.907,-.089,-.243),.054,.011,'gilt','yz',36,9)
        cap_x(s*.92,-.089,-.243,.034,.012,s)
        washer((s*.495,-.089,-.243),.089,.034,'agedIron',40)
        for x in (.543,.667):
            ring((s*x,-.089,-.243),.061,.0048,'chased','yz',38,7)
        with at(T(.48*s,-.083,-.202)@Ry(s*.092)):
            block((0,0,0),(.039,.177,.332),'darkBrass',.01)
            for y in [-.061,.061]:
                for z in [-.136,.122]:cap_x(.018*s,y,z,.015,.009,s,16)
    rod((.298,-.335,-.038),(1.124,-.335,-.038),.052,'gold',42)
    beam((.721,-.089,-.243),(.721,-.335,-.038),.057,.082,'vermilion')
    ball((1.127,-.335,-.038),.054,'gilt',30,15)
    washer((.72,-.089,-.243),.083,.069,'darkBrass',40)
    washer((.72,-.335,-.038),.077,.065,'oldgold',40)
    for x in (.784,.887,.932):
        ring((x,-.335,-.038),.052,.004,'chased','yz',40,7)
    core.info['bucketBuild']={'staves':n,'hoops':3,'studs':49}


def bail():
    for s in [-1,1]:
        x=.647*s
        rod((x,0,0),(x,0,.346),.039,'oldgold',26)
        for z in (.118,.271,.326):
            ring((x,0,z),.039,.005,'chased','xy',28,8)
        # 底环围住木桶侧面的小轴。轴心、净距沿用提水动作。
        washer((x,0,0),.082,.062,'oldgold',42)
        cap_x(s*.696,0,0,.047,.012,s)
    tube(circle((0,0,.346),.647,'xz',108,0,pi),.039,'oldgold',20)
    for d in [-1,1]:
        tube(circle((0,.037*d,.346),.647,'xz',92,0,pi),.004,'chased',7)
    for j in range(13):
        # 与提绳同心的交错绕绑。
        x=(j-6)*.0141
        z=math.sqrt(.647**2-x*x)+.346
        ring((x,0,z),.044,.008,'twine' if j%4 else 'polishedRope','yz',25,7)
    ring((0,0,1.042),.072,.022,'twine','yz',48,12)
    for j in range(2):
        pts=[]
        for t in samples(128):
            a=t*tau;u=12*a+j*pi
            d=.072+.013*cos(u)
            pts.append((.013*sin(u),d*cos(a),1.042+d*sin(a)))
        tube(pts,.011,'twine' if j else 'polishedRope',7)

def wheel():
    # 收绳轴表面保留独立螺旋槽和双捻的麻绳，轴中心在原动画曲线上。
    rod((-2.285,0,0),(2.29,0,0),.153,'gold',54)
    rod((-.656,0,0),(.656,0,0),.633,'cedar',80)
    for sign in [-1,1]:
        washer((sign*.628,0,0),.736,.048,'darkBrass',88)
        for rad in [.189,.581,.7]:
            ring((sign*.651,0,0),rad,.014,'chased','yz',76,8)
        for i in range(14):
            a=i*tau/14
            cap_x(sign*.647,.625*cos(a),.625*sin(a),.026,.022,sign,18)
    # 绳截面随螺线一同进动，第二股沿法线错开半周。
    centre=[];left=[];right=[]
    for t in samples(14*166):
        a=tau*14*t
        twist=a*17.0
        n=V((0,cos(a),sin(a)))
        p=V((-.563+1.126*t,0,0))+.656*n
        offset=.0159*(n*cos(twist)+V((1,0,0))*sin(twist))
        centre.append(p);left.append(p+offset);right.append(p-offset)
    tube(centre[::2],.031,'polishedRope',8)
    tube(left,.0239,'twine',7)
    tube(right,.0239,'polishedRope',7)
    for s in [-1,1]:
        x=s*1.586
        # 轮辋用十二段弧形木料拼合，接缝跨入铁箍。
        ring((x,0,0),1.301,.117,'beam','yz',160,16)
        for j in range(12):
            a=tau*j/12
            arc=circle((x,0,0),1.301,'yz',18,a+.0015,tau/12-.003)
            tube(arc,.122,'cedar' if j%3 else 'cedarCut',24,uvbox(j*.112,.114,1.35,.754))
            with at(T(x,0,0)@Rx(a)):
                rod((0,1.301,-.042),(0,1.301,.042),.126,'darkBrass',32)
                for z in (-.035,.035):ring((0,1.301,z),.126,.006,'chased','xy',32,7)
                cap_x(.124*s,1.301,0,.023,.019,s,16)
        for d in [-1,1]:
            ring((x+d*.116,0,0),1.31,.026,'oldgold','yz',192,12)
            for rr in [1.252,1.364]:
                ring((x+d*.105,0,0),rr,.008,'chased','yz',172,7)
        turned_x((x,0,0),[(-.231,.142),(-.231,.266),(-.224,.302),(-.202,.326),(-.191,.336),(-.164,.342),
            (-.161,.321),(-.127,.302),(-.108,.333),(.108,.333),(.127,.302),(.161,.321),(.164,.342),(.191,.336),
            (.202,.326),(.224,.302),(.231,.266),(.231,.142)],'darkBrass',72)
        for d in [-1,1]:
            for pos,r in ((.227,.279),(.181,.337),(.107,.332)):
                ring((x+d*pos,0,0),r,.008,'chased','yz',72,8)
        for i in range(8):
            with at(T(x,0,0)@Rx(tau*i/8)):
                block((0,.799,0),(.131,1.064,.131),'vermilion',.013)
                for t in [.395,.474,1.061,1.158]:
                    block((0,t,0),(.155,.042,.154),'oldgold',.009)
                for d in [-1,1]:
                    block((.062*d,.781,0),(.018,.54,.031),'carmine',.006)
                    cap_x(d*.226,.227,0,.024,.017,d,18)
                    cap_x(d*.071,.537,0,.014,.009,d,14)
                    cap_x(d*.071,1.024,0,.014,.009,d,14)
                washer((s*.112,1.304,0),.081,.036,'darkBrass',32)
                cap_x(s*.129,1.304,0,.066,.042,s,24)
        rod((x,0,1.3),(x+s*.883,0,1.3),.086,'gold',36)
        for pos,rad,ma in [(.174,.129,'darkBrass'),(.269,.098,'oldgold'),(.372,.103,'oldgold'),(.779,.107,'oldgold')]:
            washer((x+s*pos,0,1.3),rad,.053,ma,36)
        with at(T(x,0,1.3)@Ry(pi*s/2)):
            rimmed_profile((0,0,0),[(.379,.081),(.407,.112),(.447,.117),(.536,.105),(.611,.102),(.702,.111),
                        (.747,.114),(.768,.098)],'lacquer',44)
            for j in range(8):
                z=.462+j*.035
                ring((0,0,z),.104+abs(z-.589)*.075,.0032,'beam','xy',40,6)
        ball((x+s*.871,0,1.3),.126,'lacquer',32,18)
        cap_x(x+s*.987,0,1.3,.049,.018,s)
        cap_x(2.284*s,0,0,.146,.041,s)
    core.info['windlassBuild']={'rims':2,'segmentsPerRim':12,'spokesPerRim':8,'turns':14,'strands':2}


def bearings():
    for s in (-1,1):
        x=1.506*s
        block((x,0,-.49),(.197,.224,.828),'cedar',.014)
        block((x,0,-.862),(.346,.361,.087),'darkBrass',.012)
        block((x,0,-.247),(.227,.265,.074),'oldgold',.011)
        block((x,0,-.797),(.243,.28,.057),'oldgold',.007)
        for sign in [-1,1]:
            for y in [-.139,.139]:
                rod((x+sign*.133,y,-.83),(x+sign*.133,y,-.805),.017,'agedIron',12,.012)
            for z in [-.276,-.219,-.793]:
                cap_x(x+sign*.113,0,z,.017,.012,sign,14)
        rod((x-.145,0,0),(x+.145,0,0),.175,'vermilion',56)
        for end in [-1,1]:
            dx=x+end*.142
            washer((dx,0,0),.183,.038,'oldgold',56)
            ring((dx+end*.019,0,0),.103,.014,'darkBrass','yz',48,8)
            for i in range(8):
                a=tau*i/8
                cap_x(dx+end*.019,.141*cos(a),.141*sin(a),.013,.009,end,16)
        if s<0:
            for d in [-1,1]:cap_x(x+.164*d,0,0,.077,.032,d)
        block((s*1.514,0,.214),(.179,.168,.291),'cedar',.009)
        block((s*1.184,0,.349),(.836,.167,.112),'oldgold',.011)
        block((s*.826,0,.242),(.109,.149,.209),'gold',.008)
        for y in [-.0837,.0837]:
            for z in [.319,.376]:
                rod((s*.808,y,z),(s*1.558,y,z),.005,'chased',7)
        for u in (1.522,1.406,.827):
            block((u*s,0,.354),(.042,.173,.123),'darkBrass',.006)
            for d in [-1,1]:ball((u*s,.088*d,.35),.012,'chased',12,7)
        path=[(.826*s,.108,-.117)]+circle((.826*s,0,0),.108,'yz',48,0,pi)+[(.826*s,-.108,-.117)]
        tube(path,.034,'gold',22)
        for off in (-.031,.031):
            tube([V(p)+V((off,0,0)) for p in path],.0037,'darkBrass',7)
        for v in (-1,1):
            ball((s*.826,.108*v,-.117),.035,'gilt',20,12)
            cap_x(s*.859,.108*v,-.077,.011,.006,s,14)
            cap_x(s*.878,.04*v,.248,.016,.009,s,14)

def fork(driver,handle_start):
    rod((.958,0,0),(1.938,0,0),.079,'gold',48)
    rod((.945,0,0),(1.159,0,0),.112,'oldgold',48)
    washer((1.148,0,0),.118,.032,'chased',40)
    washer((.963,0,0),.114,.022,'darkBrass',40)
    for x0 in [1.218,1.251,1.31,1.691,1.72]:
        ring((x0,0,0),.079,.004,'darkBrass','yz',38,8)
    beam((1.07,0,0),(1.07,-.151,.189),.08,.076,'oldgold')
    for side in [-1,1]:
        y=driver[1]+side*.107
        rod((1.07,y,-.049),(1.07,y,.333),.032,'gilt',28)
        ball((1.07,y,-.049),.033,'gold',20,10)
        ball((1.07,y,.331),.032,'oldgold',20,10)
        for z in [-.023,.258,.29]:
            ring((1.07,y,z),.031,.003,'brassShadow','xy',26,7)
        cap_x(1.099,y,.334,.016,.011,1,18)
    rod((1.07,driver[1]-.107,.331),(1.07,driver[1]+.107,.331),.032,'gold',26)
    turned_x((0,0,0),[(1.737,.074),(1.737,.113),(1.752,.142),(1.79,.143),(1.928,.143),
                  (1.949,.133),(1.96,.091),(1.96,.012)],'oldgold',48)
    for x in (1.765,1.917,1.944):
        ring((x,0,0),.144 if x!=1.944 else .134,.005,'chased','yz',48,8)
    cap_x(1.958,0,0,.088,.062)
    with at(Rx(handle_start)):
        block((1.834,0,.293),(.107,.125,.661),'vermilion',.014)
        for z in (.146,.479):
            block((1.834,0,z),(.116,.132,.036),'gold',.006)
            cap_x(1.892,0,z,.013,.008,1,16)
        for s in [-1,1]:
            block((1.887,s*.049,.319),(.006,.007,.282),'darkBrass',.002)
        rod((1.757,0,.601),(2.296,0,.601),.047,'gold',42)
        for x in (1.935,2.291):
            washer((x,0,.601),.083,.048,'oldgold',44)
        turned_x((0,0,.601),[(1.949,.045),(1.965,.067),(1.983,.071),(2.002,.066),
            (2.083,.061),(2.162,.062),(2.228,.068),(2.256,.071),(2.275,.051)],'lacquer',44)
        for i in range(20):
            a=tau*i/20
            path=[(x,r*cos(a),.601+r*sin(a)) for x,r in [(1.98,.07),(2.028,.064),(2.108,.061),(2.18,.063),(2.251,.07)]]
            tube(path,.0016,'cedarCut',6)
        for x in (1.982,2.251):ring((x,0,.601),.071,.004,'chased','yz',44,8)
        cap_x(2.312,0,.601,.049,.025)
        cap_x(1.755,0,.601,.052,.024,-1)


def plaque_hook(c,r,form,anchor,length):
    # 从灯芯沿上环方向引出细绳。短梁与立柱相咬，内外各有一道铜扣。
    x,y,z=c
    a=V(anchor);b=V((x,y,z+r*(1.621 if form==1 else 1.393)+length))
    q=unit(b-a)
    rod(a,b+.043*q,.031,'darkBrass',16,.024)
    rod(a-V((0,0,.256)),a.lerp(b,.718),.017,'oldgold',12)
    ball(b+.054*q,.037,'chased',17,10)
    ring(b,.046,.008,'chased','yz' if abs(q.x)>.7 else 'xz',25,7)
    fitting.join(c,r,form,b,detail=True)
    lamp(c,r,form,1 if y<12 or form==1 else 0)
def scaffold(s):
    x=s*3.15
    for k in range(8):
        # 灯列靠立柱外侧。偏开爬梯的两根竖梃。
        z=k*2.43+1.15
        c=(x+s*.708,14.706,z)
        hinge=(c[0],c[1],z+.578)
        rod((x,14.67,z+.578),hinge,.039,'cedar',12)
        rod((x,14.67,z+.191),(x+s*.446,14.693,z+.578),.021,'oldgold',9)
        ring(hinge,.04,.009,'chased','yz',16,7)
        fitting.join(c,.292,0,hinge)
        lamp(c,.292,0,0 if k%3 else 1)
    # 上方檐灯悬在柱后的外挑梁上，避开风轮与摇柄轨迹。
    plaque_hook((x,15.45,24.099),.461,1,(x,14.67,24.993),.147)
    for z in [22.65,23.23,24.688,24.993,25.39]:
        block((x,14.67,z),(.246,.351,.093),'oldgold',.01)
        for side in [-1,1]:
            cap_x(x+.113*side,14.67,z,.024,.016,side,16)
    block((x,14.67,25.628),(.439,.467,.098),'darkBrass',.014)
    block((x,14.67,25.736),(.58,.63,.167),'vermilion',.026)
    block((x,14.67,25.83),(.637,.693,.058),'oldgold',.013)
    for d in [-1,1]:
        block((x,14.67+d*.304,25.738),(.555,.039,.059),'darkBrass',.006)
        for i in range(-2,3):ball((x+i*.098,14.67+d*.33,25.738),.014,'chased',12,8)
    for a in (0,1):
        xx=x+(a-.5)*.697
        rod((xx,15.17,0),(xx,15.17,22.616),.067,'bamboo',18)
        for i in range(0,58,2):
            rod((xx,15.17,i*.387+.274),(xx,15.17,i*.387+.329),.075,'cedarCut',16)
        for i in range(0,58,5):
            rod((xx,14.683,i*.387+.206),(xx,15.217,i*.387+.206),.046,'cedar',12)
            rod((x,14.67,i*.387+.206),(xx,14.683,i*.387+.206),.062,'cedar',14)
    for j in range(58):
        z=j*.387+.217
        rod((x-.411,15.17,z),(x+.411,15.17,z),.055,'cedar',16)
        for d in [-1,1]:
            xx=x+.347*d
            path=[(xx-.088*cos(a),15.17+.077*sin(a),z+.086*cos(a)) for a in (tau*i/12 for i in range(13))]
            tube(path,.012,'twine',6)
    for u in (1.77,4.776,7.4,11.99,16.66,19.86):
        for z in [-.096,0,.096]:ring((x,14.67,u+z),.179,.012,'polishedRope','xy',26,6)
def platform(s):
    for j in range(7):
        x=s*(1.516+j*.397)
        block((x,14.17,22.511),(.378,2.472,.156),'cedarCut' if j in (1,4) else 'cedar',.011)
        for d in [-1,1]:
            y=14.17+d*1.077
            rod((x,y,22.574),(x,y,22.603),.047,'darkBrass',22)
            ring((x,y,22.596),.046,.004,'oldgold','xy',24,6)
            rod((x,y,22.6),(x,y,22.619),.026,'agedIron',12,.023)
        for y in [12.941,15.408]:
            block((x,y,22.512),(.343,.032,.112),'cedarCut',.01)
    x=s*4.087
    rod((x,13.192,22.584),(x,13.192,24.085),.053,'beam',24)
    for h in [22.662,23.546,23.91,24.036]:
        ring((x,13.192,h),.054,.009,'oldgold','xy',24,8)
    plaque_hook((s*3.615,13.191,23.49),.349,2,(x,13.192,24.076),.103)
    for y in [12.978,15.37]:
        block((2.55*s,y,22.332),(3.171,.207,.22),'vermilion',.019)
        for x0 in [1.174,1.647,2.42,3.18,3.999]:
            block((x0*s,y,22.332),(.077,.232,.231),'darkBrass',.009)
            for d in [-1,1]:
                for off in [-.06,.06]:ball((x0*s,y+d*.119,22.332+off),.016,'chased',12,8)
def flume():
    block((0,13.411,22.62),(1.31,2.386,.112),'copper',.009)
    for s in (-1,1):
        x=s*.643
        block((x,13.411,22.808),(.097,2.386,.359),'cedarCut',.011)
        # 入槽端与出水口包铜，护缘往外让出落水的断面。
        block((x,13.413,22.971),(.105,2.394,.042),'oldgold',.008)
        for d in [-1,1]:
            rod((x+d*.04,12.216,22.99),(x+d*.04,14.609,22.99),.004,'chased',8)
            for z in [22.672,22.926]:
                rod((x+d*.049,12.218,z),(x+d*.049,14.582,z),.006,'darkBrass',8)
        for i,y in enumerate([12.259,12.674,13.137,13.59,14.086,14.554]):
            block((x,y,22.797),(.112,.057,.398),'darkBrass',.006)
            for d in (-1,1):
                for z in [22.702,22.912]:
                    cap_x(x+.053*d,y,z,.012,.008,d,16)
            rod((x,y,22.988),(x,y,23.003),.016,'oldgold',16,.012)
        for y in [12.16,12.222]:
            block((x,y+.061,22.812),(.116,.041,.382),'oldgold',.007)
            for z in [22.679,22.817,22.946]:
                ball((x,y+.041,z),(.017,.008,.017),'chased',12,7)
        for y in (12.267,12.65,13.133,13.592,14.088,14.542):
            block((x*.531,y,22.579),(.659,.055,.049),'darkBrass',.005)
    rod((-.682,12.22,22.659),(.682,12.22,22.659),.016,'chased',32)
    block((0,12.215,22.603),(1.351,.037,.055),'darkBrass',.006)
    for j in range(-6,7):
        ball((j*.095,12.192,22.602),(.014,.006,.014),'chased',12,6)


def tank():
    # 企口后衬将相邻两块柜壁接起。水面和木槽的空间留量取自动画。
    for s in [-1,1]:
        y=11.1+s*1.788
        x=s*2.836
        block((0,y,21.632),(5.829,.128,1.721),'beam',.011)
        block((x,11.11,21.632),(.121,3.426,1.721),'beam',.011)
        for j in range(6):
            z=20.884+j*.296
            block((0,y,z),(5.858,.174,.291),'carmine' if j%2 else 'cedar',.009)
            block((x,11.11,z),(.174,3.405,.291),'cedarCut',.009)
            # 内壁木压条沿缝排列，与水面错开。
            if j:
                rod((-2.742,y-s*.081,z-.149),(2.742,y-s*.081,z-.149),.012,'cedarCut',12)
                rod((x-s*.081,9.387,z-.149),(x-s*.081,12.813,z-.149),.012,'cedarCut',12)
        block((0,y,22.519),(5.882,.201,.063),'cedarCut',.009)
        block((x,11.11,22.519),(.197,3.415,.063),'cedar',.009)
        for d in [-1,1]:
            rod((-2.941,y+d*.085,22.55),(2.941,y+d*.085,22.55),.009,'darkBrass',10)
            rod((x+d*.086,9.39,22.55),(x+d*.086,12.83,22.55),.009,'darkBrass',10)
        for xi in (-2.805,-2,-1,0,1,2,2.805):
            block((xi,y+s*.098,21.62),(.097,.053,1.831),'darkBrass',.007)
            block((xi,y,22.54),(.092,.251,.034),'oldgold',.005)
            block((xi,y-s*.094,21.697),(.074,.032,1.685),'darkBrass',.005)
            for j in range(6):
                ball((xi,y-s*.115,20.965+j*.288),(.016,.009,.016),'oldgold',13,7)
            for d in [-1,1]:
                rod((xi,y+d*.067,22.552),(xi,y+d*.067,22.566),.015,'agedIron',12,.012)
        for j in range(3):
            z=20.855+j*.806
            block((0,y+s*.132,z),(6.028,.069,.087),'oldgold',.011)
            block((s*2.969,11.11,z),(.075,3.882,.087),'oldgold',.009)
            for xi in (-2.808,-2,-1,0,1,2,2.808):
                ball((xi,y+s*.169,z),(.022,.012,.022),'agedIron',14,7)
        for u in [-.991,0,.991]:
            block((x,11.11+u,22.532),(.219,.081,.052),'oldgold',.007)
            block((x-s*.096,11.11+u,21.649),(.038,.089,1.791),'darkBrass',.006)
            for j in range(6):
                cap_x(x-s*.112,11.11+u,20.894+j*.296,.018,.008,-s,15)
        rod((s*3.26,10.432,20.63),(s*3.26,10.432,23.823),.074,'cedar',32)
        for z in [20.797,22.347,23.493,23.714,23.813]:
            ring((s*3.26,10.432,z),.076,.01,'oldgold','xy',28,8)
        plaque_hook((s*2.771,10.432,23.202),.319,2,(s*3.26,10.432,23.757),.108)

