"""两式花冠。每道金丝沿独立路径弯折，冠片间留空，珠帘从鬓侧垂下。"""
from icon_forms import *

def scroll(side,width,height,mat='chased',thick=.011,turn=1):
    ps=[(.032,0),(.491,.052),(.954,.225),(.891,.394),(.588,.428),(.438,.344),(.562,.282),(.679,.311)]
    pts=curve([(side*x*width,-.014+.013*cos(z*8),height*z*turn) for x,z in ps],4)
    tube(pts,lambda t:thick*(.451+.62*sin(t*pi)**.61),mat,6)
    ball(pts[-1],thick*1.03,'leaf',7,5)

def leaf_panel(s,j,h,w,center):
    # 单片花冠的边丝与叶脉。片内以花心和两道卷草连接，余处透出发髻。
    gem='kingfisher' if s<0 else 'coral'
    outer=[(0,0),(.624,.074),(.863,.203),(.723,.334),(.891,.511),(.686,.665),(.439,.699),(.204,.875),(.0,1)] if s<0 else [(0,0),(.643,.075),(.996,.218),(.962,.387),(.711,.426),(.827,.636),(.488,.733),(.268,.918),(0,1)]
    for d in (-1,1):
        line=curve([(d*x*w,.034*sin(z*pi)-.032*z,h*z) for x,z in outer],3)
        tube(line,lambda f:.0144*(1.141-.588*f),'chased',7)
        inside=[V((p.x*.822,p.y+.0017,p.z*.88+.031)) for p in line]
        tube(inside,.0057,'leaf',5)
        with at(T(0,-.014,.19*h)):
            scroll(d,w*.734,h*.623,'chased',.009)
        with at(T(.078*w*d,0,.596*h)@Ry(pi)):
            scroll(d,w*.737,h*.468,'chased',.007)
        with at(T(0,-.013,.396*h)@Ry(d*.437)):
            petal(w*.212,h*.396,.035,'chased','leaf')
        for x,y in [(.756,.318),(.681,.623)]:
            ball((d*w*x,-.001,h*y),.0133,'ricePearl',7,5)
    rod((0,.016,.058),(0,-.003,.823*h),.017,'brassShadow',7,.005)
    with at(T(0,-.006,.587*h)):
        petal(w*.26,h*.347,.052,'leaf','chased',steps=6)
        cabochon((0,-.037,.083*h),.169*w,.102*h,gem if j%2 else 'coral' if s<0 else 'kingfisher',n=10)
    ball((0,-.029,h),.024 if center else .018,'ricePearl',9,6)
    if center:
        if s<0:
            # 莲心承一叶竖起的金刃纹。
            rosette((0,-.063,.255*h),w*.574,'kingfisher','chased',8,2)
            with at(T(0,-.067,.318*h)):
                for d in (-1,1):
                    trim([(.006*d,-.043,0),(.039*d,-.046,.119),(.029*d,-.043,.208),(0,-.033,.345)],.009,'leaf',6,4)
                petal(.032,.333,.041,'lapis','leaf',sides=8,steps=11)
        else:
            rosette((0,-.067,.316*h),w*.672,'coral','leaf',10,2)
            with at(T(0,-.084,.498*h)):
                for j in [-2,-1,0,1,2]:
                    with at(Ry(j*.474)@T(0,0,abs(j)*-.008)):
                        petal(.032,.156-.016*abs(j),.037,'chased','leaf')
                cabochon((0,-.042,.016),.032,.052,'kingfisher',n=11)
    else:
        cabochon((0,-.035,h*.258),w*.285,h*.157,gem if j%2 else 'lapis',n=11)
        for d in (-1,1):
            with at(T(.028*d,-.032,.135*h)@Ry(.669*d)):
                petal(.029,.194*h,.043,'chased',None,sides=4,steps=6)
def headdress(s):
    jewel='kingfisher' if s<0 else 'coral';other='coral' if s<0 else 'kingfisher'
    # 冠箍下弧顺着发际线起伏。底胎、金边、下缘珠列分层排列。
    def base(t,dz=0,r=.471):
        a=t*tau
        return (r*sin(a),.018-r*cos(a),.293+.044*cos(a)-.061*exp(-(sin(a)*4.36)**2)+dz)
    shell([[base(i/80,dz,r) for i in range(80)] for dz,r in [(-.002,.447),(.004,.477),(.037,.477),(.083,.458),(.101,.448),(.099,.405)]],'brassShadow')
    for dz,w,r in [(.002,.013,.483),(.042,.009,.482),(.088,.017,.464)]:
        tube([base(t,dz,r) for t in samples(84)],w,'chased',6)
    for j in range(68):
        ball(base(j/68,.022,.483),.0126,'ricePearl',7,4)
    for j in range(27):
        q=base(j/27,.061,.474)
        with at(T(*q)@Rz(j*tau/27)@S(1,1,.613)):
            ball((0,0,0),(.036,.016,.033),jewel if j%2==0 else 'chased',8,5)
    # 三片正冠、两片耳冠。另布背冠及鬓簪。
    for j in (-2,-1,0,1,2):
        a=j*(.721 if s<0 else .673)
        h=([.93,.717,.502] if s<0 else [.716,.639,.48])[abs(j)]
        w=([.233,.206,.161] if s<0 else [.252,.22,.177])[abs(j)]
        x,y,z=base(a/tau,.041,.464)
        with at(T(x,y,z)@Rz(a)@Ry(j*.193)@Rx(.017 if not j else .164)):
            leaf_panel(s,j,h,w,j==0)
    for j in range(-2,3):
        a=pi+j*.591
        x,y,z=base(a/tau,.053,.459)
        with at(T(x,y,z)@Rz(a)@Ry(.063*j)@Rx(.251)):
            for d in (-1,1):
                trim([(0,0,0),(.091*d,.004,.082),(.104*d,.011,.203),(.0,.02,.321)],.012,'chased',6,4)
            cabochon((0,0,.151),.065,.107,other,n=11)
            ball((0,0,.321),.019,'ricePearl',8,6)
    for d in (-1,1):
        # 横簪伸在花叶后面。
        p=V((.35*d,.129,.481));q=V((.81*d,.14,.769 if s<0 else .647))
        rod(p,q,.013,'chased',8,.008)
        pearl_drop(q,.084,.022,'coral')
        with at(T(.536*d,-.112,.36)@Rz(.613*d)@Ry(.605*d)):
            for j in range(5):
                with at(Ry((.391*j-.724)*d)):
                    petal(.034,.322-.026*abs(j-2),.046,'chased' if j%2 else 'leaf','chased')
        with at(T(.503*d,-.206,.314)@Rz(.676*d)):
            rosette((0,0,0),.158 if s<0 else .176,other,'leaf' if s<0 else 'chased',9,2)
        # 轻轻下坠的璎珞与长短步摇。
        for j in range(3):
            x=(.517+.065*j)*d;z=.286+.034*j;y=-.174+.056*j
            reach=[.338,.539,.46][j]*(.91 if s<0 else 1.11)
            pts=curve([(.517*d,-.157,.321),(x,y,z-.079),(x+.018*d,y-.016,z-reach*.656),(x+.041*d,y+.012,z-reach)],6)
            strand(pts,round(reach/.039),.0148,lambda k:'ricePearl' if k%4 else 'chased',facets=7,lat=4)
            pearl_drop(pts[-1],.124 if j==1 else .083,.0215 if j!=1 else .028,jewel if j!=2 else other,9)
        for j in (0,1):
            pts=curve([(.022*d,-.47,.363),(.207*d,-.458,.297-.044*j),(.374*d,-.368,.301-.046*j),(.485*d,-.254,.382)],6)
            strand(pts,16 if j==0 else 14,.0117 if j==0 else .0136,'chased' if j==0 else 'ricePearl',facets=7,lat=4)
    rosette((0,-.48,.317),.081,jewel,'chased',7)
    pearl_drop((0,-.492,.261),.066,.0177,other)
    # 顶珠与莲苞，保留盘髻的起伏。
    with at(T(0,.077,1.103 if s<0 else 1.006)):
        lathe((0,0,0),[(-.06,.139),(-.043,.171),(0,.132),(.056,.139),(.071,.069),(.11,.046),(.127,.02)],'chased',24)
        for j in range(9):
            with at(Rz(j*tau/9)@T(0,-.122,-.047)@Rx(.392)):
                petal(.039,.162,.034,'chased','leaf',steps=5,sides=4)
        ball((0,0,.128),(.071,.071,.102),jewel,15,9)
        pearl_drop((0,0,.263),.077,.026,'ricePearl')
