"""文殊青狮与普贤白象。坐骑体块以连续雕塑表面成形，局部叠加卷毛、鬓、牙、蹄甲、络头和胸铃。"""
from icon_forms import *
from icon_robes import edge
from icon_clay import Clay
from figures import tassel
from mathutils.bvhtree import BVHTree

def charm(c,r,colors=('kingfisher','coral'),threads=14,m='silk'):
    # 錾金铃身、舌、环和分丝。
    with at(T(*c)@S(r)):
        ring((0,0,0),.367,.091,'chased','xz',16,6)
        lathe((0,0,0),[(-1.299,.907),(-1.194,.915),(-.98,.693),(-.781,.636),(-.52,.451),(-.354,.276),(-.282,.2),(-.217,.061)],'chased',21)
        for z,r0 in [(-1.19,.9),(-1.04,.773),(-.721,.613),(-.286,.211)]:
            ring((0,0,z),r0,.048,'leaf','xy',22,5)
        for j in range(8):
            a=tau*j/8
            ball((.716*cos(a),.716*sin(a),-.921),.098,colors[j%2],7,5)
        ball((0,0,-1.31),.266,'brassShadow',12,7)
        for j in range(threads):
            a=tau*j/threads
            trim([(.11*cos(a),.11*sin(a),-1.371),(.288*cos(a),.261*sin(a),-1.916),(.57*cos(a+.26),.482*sin(a+.26),-2.617),(.677*cos(a+.57),.533*sin(a+.57),-3.252-.316*cos(3*a))],lambda f:.099+.018*f,m if j%4 else 'chased',5,3)

def anklet(c,r):
    with at(T(*c)):
        lathe((0,0,0),[(-.115,r*.99),(-.093,r*1.039),(.083,r*1.012),(.096,r*.934)],'brassShadow',23)
        for z in [-.099,.078]:ring((0,0,z),r*1.03,.018,'chased','xy',22,5)
        for j in range(13):
            a=tau*j/13
            ball((r*1.034*cos(a),r*1.034*sin(a),-.011),(.034,.034,.047),'kingfisher' if j%2 else 'chased',8,5)

def elephant_body(points):
    # 依据木雕扫描的四处足底点群重取步态。收拢膝下，高处扩成象肩。
    x,y,z=points.T
    feet=[]
    clay=Clay(.0293)
    clay.oval((0,.304,1.882),(1.031,1.623,1.016),.273)
    clay.oval((0,1.09,1.808),(.973,1.045,.958),.226)
    clay.oval((0,-.809,2.038),(.942,.938,.989),.159)
    clay.oval((0,-1.13,2.229),(.835,.791,.823),.272)
    for j,(y1,y2) in enumerate([(-2.25,-.78),(-.61,.42),(.524,1.339),(1.34,2.142)]):
        mask=(z<.132)&(y>y1)&(y<y2)
        u,v=points[mask,:2].mean(axis=0)
        d=(-1,1)[j%2];rear=1 if j>1 else -1
        tip=V((d*.507+u*.215,float(v)*.806-.071,.014))
        feet.append(tip)
        knee=V((d*.532,tip.y*.704+rear*.264,.836))
        shoulder=V((.528*d,rear*.862+.047,1.699))
        p=tip+V((0,0,.297))
        clay.oval(shoulder,(.453,.591,.779),.211)
        clay.bone(shoulder,knee,.399,.293,.199)
        clay.bone(knee,p,.291,.272,.082)
        clay.oval(p+V((0,-.023,-.127)),(.336,.382,.231),.087)
    # 双颅丘、额与下颌，过渡到鼻根。
    clay.oval((0,-1.587,2.496),(.783,.697,.793),.144)
    clay.oval((0,-1.92,2.152),(.609,.442,.509),.124)
    clay.oval((0,-1.908,1.931),(.427,.398,.363),.092)
    for d in (-1,1):
        clay.oval((d*.244,-1.629,2.851),(.492,.561,.494),.127)
        clay.oval((d*.465,-1.913,2.253),(.263,.341,.362),.112)
        clay.oval((d*.358,-2.156,2.097),(.215,.261,.213),.11)
        clay.oval((d*.534,-2.132,2.537),(.19,.144,.094),-.055)
    clay.oval((0,-2.136,2.361),(.338,.29,.392),.138)
    idx=len(core.mesh.v)
    first=len(core.mesh.f)
    pts=clay.finish('elephantClay',rounds=3)
    tree=BVHTree.FromPolygons(pts.tolist(),[[x-idx for x in f] for f in core.mesh.f[first:]])
    for j in range(idx,len(core.mesh.v)):
        # 四足在座上有共同的接触面。局部高度换算后再转回父节点。
        p=core.world.inverted()@(V(core.mesh.v[j])+core.mesh.origin)
        if p.z<.053:
            p.z=.007+.046*(max(0,p.z)/.053)**2
            core.mesh.v[j]=tuple(core.world@p-core.mesh.origin)
    for j,pt in enumerate(feet):
        for n in range(5):
            a=(n-2)*.543
            with at(T(*(pt+V((.294*sin(a),-.327*cos(a)-.023,.098))))@Rz(a)@Rx(.287)):
                ball((0,0,0),(.086,.041,.09),'tooth',12,7)
                trim([(-.063,-.013,.004),(-.052,-.028,.054),(0,-.024,.081),(.052,-.028,.054),(.063,-.013,.004)],.0051,'warmClay',5,3)
        for k in range(3):
            r=.287+.021*k
            trim([pt+V((r*sin(a),-r*cos(a),.307-.026*k-.008*cos(4*a))) for a in np.linspace(-1.379,1.379,19)],.0059,'tooth',4,1)
        mid=pt.lerp(V(((-1,1)[j%2]*.532,pt.y*.704+(.264 if j>1 else -.264),.836)),.27)
        mid.z=.496
        anklet(mid,.311)
    tail=curve([(0,1.838,2.116),(.118,2.142,1.739),(.336,2.237,1.168),(.598,2.073,.849)],8)
    tube(tail,lambda t:.068-.035*t,'elephantClay',12)
    for k in range(8):
        a=tau*k/8
        wick([tail[-2],tail[-1]+V((.077*cos(a),.07*sin(a),-.106)),tail[-1]+V((.13*cos(a),.098*sin(a),-.299)),tail[-1]+V((.257,.093*sin(a),-.304))],.032,'brassShadow',6,4)

    return tree

def ear(side):
    # 双层扇耳。耳缘从头后翻出，内沟由一组向下的弧线收拢。
    knots=[(0,.721,-1.759,2.754),(.098,.879,-1.697,3.027),(.228,1.182,-1.465,3.002),(.386,1.337,-1.259,2.726),(.518,1.271,-1.137,2.41),(.671,1.115,-1.224,2.037),(.817,.918,-1.407,1.967),(.934,.737,-1.63,2.274),(1,.721,-1.759,2.754)]
    origin=V((.674,-1.717,2.493))
    def surface(t,v,k=0):
        q=V(interp(knots,t))
        p=origin.lerp(q,v)
        p.y+=.081*sin(v*pi)-.034*cos(v*6.131*pi+.473*t)*v
        p.y+=v*(.022*sin(t*31.5)+.014*sin(t*44.1))
        p.z+=v**3*.021*sin(11*t*tau)
        p.y+=k*(.122-.061*v)
        p.x*=side
        return p
    for k,m in [(0,'elephantEar'),(1,'elephantClay')]:
        grid([[surface(t,v,k) for t in samples(64)] for v in samples(14)],m,flip=(side==1)^bool(k))
    edge0=[surface(t,1) for t in samples(64)]
    grid([edge0,[surface(t,1,1) for t in samples(64)]],'elephantClay',flip=side>0)
    tube(edge0,.037,'elephantClay',7)
    tube([surface(t,.913)-V((0,.014,0)) for t in samples(68)],.011,'chased',5)
    for i in range(9):
        t=.189+.076*i
        wick([surface(t-.037*sin(v*pi),v)-V((0,.007,0)) for v in np.linspace(.097,.816,21)],.0123,'tooth',5,1)
    charm(surface(.742,1),.111,m='silk')

def elephant_features(tree):
    def forehead_surface(p,d=.019):
        x,y,z=p
        hit=tree.ray_cast(V((x,-4.65,z)),V((0,1,0)))[0]
        return V((x,(hit.y if hit else y)-d,z))

    for d in (-1,1):
        ear(d)
        with at(T(.539*d,-2.102,2.53)@Rz(.751*d)@Ry(-.036*d)):
            # 杏眼与垂睑。
            ball((0,.01,.004),(.142,.058,.081),'brassShadow',24,10)
            ball((0,-.027,.006),(.11,.054,.064),'pupil',22,10)
            ball((-.024*d,-.078,.017),(.044,.013,.044),'black',14,8)
            ball((-.042*d,-.088,.042),.013,'ricePearl',9,6)
            for j,sg in enumerate((-1,1)):
                arc=[((t-.5)*d*.296,-.012-.035*sin(pi*t),sg*.074*sin(t*pi)+.02*t) for t in samples(21)]
                wick(arc,.022 if sg==1 else .014,'elephantClay',6,1)
                wick([(x,y-.019,z) for x,y,z in arc],.0074,'brassShadow',5,1)
            for j in range(3):
                path=[((t-.5)*.319*d,-.014-.007*sin(pi*t),.112+.026*j+.055*sin(t*pi)+.017*t) for t in samples(17)]
                wick(path,.009 if not j else .005,'warmClay' if not j else 'tooth',5,1)
        tusk=curve([(d*.33,-2.087,2.148),(d*.409,-2.344,1.994),(d*.536,-2.726,1.91),(d*.649,-3.079,1.968),(d*.711,-3.293,2.222)],8)
        tube(tusk,lambda t:.138*(1.011-t**1.358),'tooth',21)
        for a,b,w,m in [(5,8,.145,'chased'),(8,12,.136,'brassShadow'),(11,13,.123,'chased')]:
            tube(tusk[a:b+1],w,m,20)
        for j in range(5):
            t=j*pi/5
            ball(tusk[9]+V((d*.129*sin(t),-.052,.121*cos(t))),.025,'kingfisher' if j%2 else 'coral',8,5)
        # 侧额的小金绦与披挂。
        forehead=curve([(0,-2.342,2.707),(d*.321,-2.242,2.751),(d*.581,-2.058,2.854),(d*.749,-1.717,2.937),(d*.623,-1.296,2.812)],6)
        forehead=[forehead_surface(p,.041) if j<16 else p for j,p in enumerate(forehead)]
        tube(forehead,.033,'brassShadow',9)
        strand(forehead,19,.035,lambda j:'chased' if j%2 else 'coral',facets=8)
        strand([p+V((0,-.009,.079)) for p in forehead],26,.0194,'ricePearl',facets=7)
        for j,p in enumerate(forehead[3:19:3]):
            pearl_drop(p,.089,.027,'kingfisher' if j%2 else 'chased')
        for j in range(3):
            path=curve([(0,-1.834,1.404-.078*j),(.554*d,-1.711,1.47-.076*j),(.89*d,-1.252,1.746-.056*j),(1.016*d,-.892,2.096),(.991*d,-.57,2.538),(.524*d,-.443,2.964)],6)
            strand(path,23,.082 if not j else .038,lambda k:'chased' if k%3==0 else ('kingfisher' if not j else 'coral' if j==1 else 'ricePearl'),facets=8)
            if not j:
                for t in (.25,.47):charm(bylen(path,t),.085)
    # 披额的织金三角饰。
    def headband(t,f):
        x=(.195+.17*f)*t
        z=2.657+.52*f+.067*abs(t)*(1-.54*f)
        y=-2.352+.12*f+.333*f**3+.051*t*t
        return forehead_surface((x,y,z),.032)
    cloth=[[headband(t,f) for t in np.linspace(-1,1,21)] for f in samples(24)]
    grid(cloth,'kasaya',tab(1,.22,.141,.6,.753))
    for k in (0,-1):tube([row[k] for row in cloth],.017,'chased',7)
    for k in (-1,0):tube(cloth[k],.011,'chased',7)
    strand([headband(t,.917) for t in np.linspace(-1,1,37)],19,.0174,'ricePearl')
    with at(T(*headband(0,.523))@Rx(-.379)):
        rosette((0,0,0),.198,'kingfisher','chased',10,2)
        cabochon((0,-.103,-.194),.043,.068,'coral')
    pearl_drop((0,-2.472,2.676),.164,.042,'kingfisher')
    charm((0,-1.887,1.285),.166)


def trunk():
    path=curve([(0,-2.094,2.572),(0,-2.312,2.322),(.017,-2.488,1.957),(.05,-2.553,1.526),(.134,-2.58,1.051),(.226,-2.778,.786),(.259,-3.106,.846),(.127,-3.296,1.095),(-.019,-3.367,1.228)],17)
    profile=[(0,.281),(.131,.293),(.279,.247),(.51,.201),(.724,.169),(.903,.126),(.962,.112),(1.,.142)]
    def radius(t):
        w,=interp(profile,t)
        return w*(1.+.009*cos(52*pi*t)+.018*sin(26*pi*t+.314*cos(t*9)))
    rows=section(path,radius,lambda t:radius(t)*.969,(1,0,0),'elephantClay',32,
       flutes=lambda t,a:1+.026*cos(2*a)+.018*cos(5*a+.812*t))
    for j in range(19,len(rows)-5,3):
        lo=rows[j];step=j/(len(rows)-1)
        t=(path[j+1]-path[j-1]).normalized()
        crest=[]
        for n in range(33):
            f=n*tau/32
            q=lo[n%32];p=path[j];v=q-p
            crest.append(q+t*.0095*sin(3*f+j*.63)+v*.0016)
        tube(crest,(.003+.0024*sin(step*13)**2),'tooth' if j%9 else 'elephantEar',5)
    for a in [0,16]:
        line=[row[a] for row in rows]
        wick(line[18:-8],.0075,'tooth',5,1)
    p=path[-1];axis=unit(p-path[-2]);x=unit(rows[-1][0]-p);y=axis.cross(x)
    shape=[(.0,.14),(.018,.136),(.028,.109),(.022,.066),(.019,.005)]
    shell([[p+axis*z+(x*cos(tau*j/24)+y*sin(tau*j/24))*r for j in range(24)] for z,r in shape],'elephantEar')
    for d in (-1,1):
        q=p+x*.061*d
        rod(q+axis*.022,q+axis*.03,.044,'brassShadow',15)
        tube([q+axis*.028+(.041*x*cos(a*tau)+.053*y*sin(a*tau)) for a in samples(19)],.009,'elephantClay',6)
def elephant(points):
    tree=elephant_body(points)
    elephant_features(tree)
    trunk()


def lion_body():
    # 连续的肩胛、腹部、肘膝和四爪。
    clay=Clay(.0332)
    clay.oval((0,.12,1.764),(1.086,1.801,.953),.309)
    clay.oval((0,-.902,1.831),(1.044,1.068,.994),.19)
    clay.oval((0,1.074,1.635),(1.068,.956,.957),.178)
    feet=[]
    for d in (-1,1):
        for k in (-1,1):
            x=d*(.694 if k<0 else .722);y=k*1.109+.163*d
            h=V((x,y,1.611))
            elbow=V((x+.081*d,y+.176 if k<0 else y-.229,1.007))
            wrist=V((x,y-.046 if k<0 else y+.186,.489))
            foot=wrist+V((d*.071,-.243,-.273))
            clay.oval(h,(.529,.708,.832),.214)
            clay.bone(h,elbow,.488,.346,.167)
            clay.bone(elbow,wrist,.362,.261,.097)
            clay.oval(foot,(.419,.47,.218),.126)
            for j in [-1.5,-.5,.5,1.5]:
                toe=foot+V((j*.204,-.407+.063*j*j,-.043))
                clay.oval(toe,(.139,.263,.182),.066)
                q=toe+V((0,-.183,.051))
                claw=curve([q,q+V((.017*j,-.071,-.036)),q+V((.031*j,-.107,-.093)),q+V((.035*j,-.126,-.154))],4)
                tube(claw,lambda t:.074*(1.012-t**1.026),'chased',11)
                for u in (-1,1):
                    wick([toe+V((u*a,b,c)) for a,b,c in [(.084,.096,.128),(.111,-.056,.109),(.108,-.143,.084),(.072,-.217,.045)]],.0086,'verdigris',5,3)
            feet.append(wrist)
    clay.finish('malachite',rounds=3)
    for p in feet:
        anklet(p+V((0,.041,.108)),.318)
    # 上扬的尾和多股弯卷的绒穗。
    t=curve([(0,1.513,1.619),(.51,2.024,1.891),(1.119,2.209,2.683),(1.733,1.996,2.797),(1.982,1.59,2.416),(1.899,1.295,1.98)],7)
    tube(t,lambda v:.16-.068*v,'malachite',14)
    for n in range(9):
        a=n*tau/9
        ps=curve([t[-3],t[-1]+V((.096*cos(a),.128*sin(a),.002)),V((1.813+.192*cos(a+.781),1.194+.168*sin(a),1.79)),
            V((1.769+.217*cos(a+1.57),1.049+.159*sin(a+1),1.564)),V((1.839+.161*cos(a+2.13),.781+.18*sin(a+2),1.391)),
            V((2.036+.094*cos(a+2.8),.679+.061*sin(a),1.424))],5)
        tube(ps,lambda f:.099*sin(.04+pi*f*.982)**.733,'glaze' if n%2 else 'malachite',8)
        tube([p+V((.061*cos(a),.059*sin(a),0)) for p in ps],lambda f:.012*(.045+sin(f*pi)**.59),'chased',5)

def mane_lock(d,a,j,layer):
    # 狮鬃以捲云形狮螺围合，根部大、梢部小，向侧面逐渐扫起。
    h=.278+.037*sin(j*3.46+layer)
    center=V(((1.023+layer*.062)*sin(a),-.416+.465*layer,.962*cos(a)))
    with at(T(*center)@Ry(a)@Rx(-.498-layer*.691)@S(h)):
        def strand_point(t,r):
            th=-.847+2.316*pi*t**1.324
            size=(1.145-1.016*t)
            return V((d*size*cos(th),-.316-.811*t-.157*sin(pi*t)-r,size*sin(th)))
        ball((0,.102,-.048),(.907,.79,.965),'verdigris',19,11)
        ps=[strand_point(t,0) for t in samples(31)]
        tube(ps,lambda t:.338*(1.243-.976*t),'glaze' if j%2 else 'malachite',9)
        for n in (0,1):
            q=[strand_point(t,.318*(1.243-.976*t))+V((.088*n,.001,.092*n)) for t in samples(31)]
            tube(q,lambda t:(.037 if n else .061)*(.143+sin(pi*t)**.593),'chased' if not n else 'verdigris',5)
        ball(ps[-1],.143,'chased',11,7)
        for row in range(3):
            pts=[V((d*(.938-row*.18)*cos(1.281+1.166*t),.074+.482*sin(t*pi),(.969+.057*row)*sin(1.281+1.166*t))) for t in samples(12)]
            wick(pts,.041,'malachite' if row!=1 else 'chased',5,1)
        if not layer:
            for u in [-1,1]:
                with at(T(d*.224*u,.006,.31)@Ry(.688*d*u)):
                    petal(.163,1.12,.333,'glaze' if u<0 else 'chased',None,sides=4,steps=6)
def muzzle():
    clay=Clay(.0175)
    clay.oval((0,-.109,.021),(.972,.836,.936),.163)
    clay.oval((0,-.684,.186),(.792,.351,.561),.128)
    clay.oval((0,-.999,.158),(.304,.294,.321),.094)
    for d in (-1,1):
        clay.oval((.696*d,-.423,-.011),(.314,.481,.516),.142)
        clay.oval((.466*d,-.903,.341),(.265,.203,.229),-.062)
        clay.oval((.285*d,-.937,-.06),(.368,.418,.264),.076)
        clay.oval((.572*d,-.834,-.091),(.235,.24,.24),.056)
    # 下颌及微张的口
    clay.oval((0,-.687,-.64),(.66,.433,.304),.096)
    clay.oval((0,-.961,-.632),(.569,.277,.172),.058)
    clay.finish('malachite',rounds=3)
    # 暗口腔、唇沿与舌床，上下牙依口角渐尖。
    ball((0,-.931,-.412),(.623,.274,.289),'underglaze',28,14)
    ball((0,-1.074,-.42),(.513,.148,.212),'sable',26,12)
    ball((0,-1.169,-.523),(.319,.088,.093),'rouge',18,9)
    wick([(0,-1.247,-.492),(0,-1.252,-.532),(0,-1.248,-.571)],.005,'cinnabar',5,4)
    for d in (-1,1):
        p=[(.0,-1.232,-.634),(.189,-1.223,-.657),(.424,-1.176,-.606),(.605,-1.109,-.437),(.664,-1.067,-.212),(.631,-1.036,-.103)]
        trim([(x*d,y,z) for x,y,z in p],lambda t:.051*(1.144-.617*t),'cinnabar',9,5)
        trim([(x*d,y+.015,z-.066) for x,y,z in p],lambda t:.037*(1.107-.639*t),'chased',8,5)
        for j in range(2):
            x=d*(.076+.139*j)
            section(curve([(x,-1.218,-.629),(x,-1.237,-.554),(x*.976,-1.241,-.468-.016*j)],4),
              lambda t:.064*(1.019-t**3),lambda t:.056*(1.03-t*t),(1,0,0),'tooth',11)
            section(curve([(x,-1.201,-.121),(x,-1.23,-.215),(x,-1.244,-.312+.026*j)],4),
              lambda t:.066*(1.03-t**3.6),lambda t:.054*(1.014-t*t),(1,0,0),'tooth',11)
        for base,sign in [(.337,1),(.476,-1)]:
            fang=[(d*x,y,z) for x,y,z in ([(base,-1.217,-.609),(.329,-1.266,-.457),(.344,-1.238,-.352),(.379,-1.171,-.261)] if sign>0 else [(base,-1.179,-.149),(.461,-1.231,-.302),(.446,-1.192,-.431),(.388,-1.163,-.533)])]
            tube(curve(fang,6),lambda f:.077*(1.03-f**1.34),'tooth',13)
        # 狮吻、两层胡须和须孔。
        with at(T(.261*d,-1.186,-.046)@Ry(-d*.184)@Rz(d*.235)):
            ball((0,0,0),(.377,.192,.234),'tooth',27,16)
            for j in range(3):
                for k in range(4-j):
                    x=(-.091+.087*k+.024*j)*d;z=.014-.051*j
                    y=-.192*sqrt(max(.011,1-(x/.377)**2-(z/.234)**2))
                    ball((x,y,z),(.015,.009,.013),'brassShadow',7,5)
        for j in range(3):
            x=.416+.081*j
            ps=[(d*x,-1.326+.039*j,-.104+.067*j),(d*.726,-1.236,-.032+.067*j),(d*.876,-1.113,.014+.056*j),
                (d*1.044,-.911,.176+.049*j),(d*.988,-.903,.298+.049*j),(d*.922,-.936,.247+.057*j)]
            trim(ps,lambda t:.021*(1.176-t),'chased' if j%2==0 else 'tooth',7,6)
        for k in range(3):
            wick([(d*x,y,z) for x,y,z in [(.321+.12*k,-1.109,-.714),(.413+.102*k,-1.101,-.811),(.622+.114*k,-1.033,-.832),(.818+.081*k,-.871,-.742),(.882+.091*k,-.683,-.581)]],.067,'glaze' if k%2 else 'chased',7,4)
    # 鼻镜、鼻孔、脊沟。左右卷鼻翼由连续截面过渡。
    with at(T(0,-1.361,.115)@Rx(.139)):
        section(curve([(0,-.033,-.126),(0,0,-.061),(0,0,.044),(0,.057,.146)],5),
            lambda t:interp([(0,.022),(.247,.135),(.604,.299),(.863,.275),(1,.01)],t)[0],
            lambda t:.134*(.219+sin(pi*t)**.691),(1,0,0),'indianInk',32)
        for d in (-1,1):
            with at(T(d*.176,-.124,.024)@Rz(.297*d)@Ry(-.204*d)):
                ball((0,0,0),(.09,.034,.047),'black',16,9)
                wick([(-.083*d,-.011,-.016),(-.034*d,-.043,.041),(.044*d,-.032,.056),(.083*d,.003,.026)],.014,'brassShadow',7,6)
        trim([(0,-.171,.067),(0,-.148,-.013),(0,-.063,-.103),(0,-.022,-.191)],.008,'sable',6,4)

def lion():
    lion_body()
    with at(T(0,-1.477,2.291)@Rz(-.089)@Rx(-.052)):
        muzzle()
        for layer,n in [(0,15),(1,14)]:
            for j in range(n):
                a=(j+.511*layer)*tau/n
                mane_lock(-1 if sin(a)<0 else 1,a,j,layer)
        for d in (-1,1):
            # 卷叶耳、眼与外翻的云形眉弓。
            with at(T(.868*d,-.426,.762)@Rz(.596*d)@Ry(.563*d)):
                petal(.255,.579,.241,'malachite','chased',sides=10,steps=12)
                with at(T(0,-.048,.014)):petal(.179,.482,.201,'brassShadow','leaf',sides=9,steps=10)
            with at(T(.427*d,-.913,.342)@Rz(.321*d)@Ry(-d*.097)):
                ball((0,0,0),(.253,.134,.229),'chased',24,14)
                ball((0,-.052,0),(.22,.143,.194),'tooth',24,14)
                ball((-.022*d,-.142,.006),(.148,.077,.155),'brassShadow',22,13)
                ball((-.031*d,-.158,.007),(.122,.091,.133),'pupil',23,12)
                ball((-.063*d,-.241,.063),.026,'ricePearl',9,6)
                for k in [-1,1]:
                    ps=[(.273*d*(2*t-1),-.064-.083*sin(t*pi),.176*k*sin(t*pi)+.057*t-.048) for t in samples(21)]
                    wick(ps,.037,'indianInk' if k==1 else 'malachite',7,1)
            brow=[(.095,-1.092,.356),(.218,-1.099,.56),(.442,-1.049,.669),(.689,-.916,.703),(.848,-.854,.836),(.761,-.81,.951),(.685,-.879,.874)]
            for k in range(3):
                path=[(d*(x+.024*k),y-.061*cos(k*1.61)+.037*k,z+.078*k) for x,y,z in brow]
                wick(path,.062 if k else .106,'chased' if not k else 'glaze' if k==1 else 'leaf',10,5)
            for j in range(3):
                path=[(.118*d,-1.008-.029*j,.312-.038*j),(.063*d,-1.092-.012*j,.404-.031*j),(.16*d,-1.13,.474-.048*j)]
                wick(path,.029,'chased',6,5)
        with at(T(0,-.984,.739)@Rx(-.361)):
            rosette((0,0,0),.186,'coral','chased',9,2)
        for j in range(-2,3):
            with at(T(j*.068,-1.097,-.762)@Ry(j*.309+pi)):
                petal(.084,.347-.028*abs(j),.108,'chased' if j%2 else 'glaze','leaf')
    for d in (-1,1):
        line=curve([(0,-1.842,1.115),(.526*d,-1.669,1.111),(.964*d,-1.455,1.321),(1.182*d,-1.144,1.696),(1.104*d,-.854,2.136)],6)
        strand(line,18,.093,lambda i:'chased' if i%3 else 'coral',facets=10,lat=6)
        strand([q-V((0,0,.101)) for q in line],23,.039,'ricePearl')
    charm((0,-1.966,1.046),.198)
    # 原狮胸穗使用十股随机线，保留后续街道布灯的随机相位。
    for i in range(10):random.random()

