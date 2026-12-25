"""可拆装的瓦头、滴水、斗拱、角铎和正脊吻。局部 X 沿檐，Z 向上，檐外朝负 Y。"""
from icon_forms import *
import mesh as core
from math import floor

FLARE='leaf'
RIM='chased'
UNDER='brassShadow'
GLAZE='kilnJade'
BLUE='kilnBlue'
INK='indigo'

def ring(c,r,w,ma,plane='xy',k=32,n=6):
    """整圈车出的圆线在两个方向都闭合，反光沿着口沿连续转过接缝。"""
    with at(T(*c)@({'xy':I,'xz':Rx(pi/2),'yz':Ry(pi/2)}[plane])):
        start=verts([((r+w*cos(tau*j/n))*cos(tau*i/k),
            (r+w*cos(tau*j/n))*sin(tau*i/k),w*sin(tau*j/n)) for i in range(k) for j in range(n)])
        idx=lambda i,j:start+(i%k)*n+j%n
        for i in range(k):
            for j in range(n):
                core.mesh.poly((idx(i,j),idx(i+1,j),idx(i+1,j+1),idx(i,j+1)),ma,
                    ((i/k,j/n),((i+1)/k,j/n),((i+1)/k,(j+1)/n),(i/k,(j+1)/n)),True)

def rimmed_profile(c,rows,ma,sides):
    shell([[V(c)+V((r*cos(tau*k/sides),r*sin(tau*k/sides),h)) for k in range(sides)] for h,r in rows],ma,uvbox(0,0,2,1))

def carved_block(c,d,ma,bevel=.015,rich=True):
    if not rich:
        box(c,d,ma);return
    x,y,z=c;w,h,t=(v/2 for v in d)
    b=min(bevel,t*.42,w*.41,h*.41)
    def plane(r,u):
        a=w-r;v=h-r;e=max(.0004,b-r*.688)
        return [(x+xx,y+yy,z+u) for xx,yy in ((a-e,v),(-a+e,v),(-a,v-e),(-a,-v+e),(-a+e,-v),(a-e,-v),(a,-v+e),(a,v-e))]
    p=[plane(b,-t),plane(0,-t+b),plane(0,t-b),plane(b,t)]
    shell(p,ma,uvbox(0,0,2,.78),sm=False)
    face(p[0],ma,flip=True);face(p[-1],ma)
def foil_petals(c,n,w,h,m,k,cupped=True):
    """绕瓦当与抱头莲心做有筋线的曲瓣。局部负 Y 朝外。"""
    for i in range(n):
        with at(T(*c)@Ry(tau*i/n)):
            rows=[]
            for t in samples(15 if k>1 else 3):
                z=h*(.17+.831*t)
                r=w*(.019+sin(pi*t**1.38)**.625)
                rows.append([(r*v,-h*(.031+sin(t*pi)*(.144+.061*v*v+.032*cos(tau*v))+.119*t*t),
                    z-h*.044*v*v*sin(pi*t)) for v in ([-1,-.78,-.53,-.24,0,.24,.53,.78,1] if k>1 else [-1,0,1])])
            grid(rows,m)
            if k>1 and cupped:
                for line,radius,material in ((4,.018,FLARE),(0,.012,RIM),(-1,.012,RIM)):
                    wick([v[line] for v in rows],radius*h,material,6,1,.12)
                for j in (-1,1):
                    trim([rows[t][4+j*offset] for t,offset in ((4,0),(7,1),(10,2),(12,2))],
                        lambda t:h*.009*(.1+sin(t*pi)),FLARE,5,3)
                ball(rows[11][4],(.052*h,.041*h,.074*h),RIM,10,6)
def drip(b):
    # 下缘收成两瓣与尖嘴，两层胎壁之间保留暗色收边。
    rich=b==2;n=(4,12,48)[b]
    def pt(u,t,dy=0):
        x=2*u-1
        base=-.018+.045*x*x
        z=mix(base,base-.038-.068*(1.-abs(x)**.61)-.012*sin(2*pi*abs(x)),t)
        # 上缘兜住两侧瓦当，金线在外圈背后收口。
        setback=.052*smoothstep(abs(x)) if abs(x)>.0 else 0
        return (.14+.118*x,-.137-.021*t+setback+dy,z)
    def smoothstep(t):
        t=clamp((t-.37)/.63)
        return t*t*(3.-2.*t)
    rows=[[pt(j/n,t) for j in range(n+1)] for t in ([1,.79,.225,0] if rich else [1,0])]
    grid(rows,GLAZE)
    if b==0:return
    grid([rows[0],[pt(j/n,1,.026) for j in range(n+1)]],BLUE)
    grid([[pt(j/n,0,.041) for j in range(n+1)],rows[-1]],BLUE)
    tube([pt(j/n,.926,-.003) for j in range(n+1)],.0047,RIM,10 if rich else 4)
    if rich:
        grid([[pt(j/n,0,.026) for j in range(n+1)],[pt(j/n,1,.026) for j in range(n+1)]],BLUE)
        for i in (-1,1):
            us=lambda a:.5+i*a
            scroll=[(0,.795),(.063,.501),(.181,.618),(.302,.296),(.221,.193),(.162,.394),(.088,.221),(0,.355)]
            trim([pt(us(a),v,-.0042) for a,v in scroll],.00345,'oldgold',8,7)
            wick([pt(us(a),v,-.0039) for a,v in [(0,.831),(.099,.664),(.157,.693),(.258,.748)]],.00123,FLARE,6,5)
            ball(pt(us(.19),.415,-.0045),(.0035,.003,.0042),'ricePearl',12,7)
        cabochon(pt(.5,.481,-.005),.0102,.0178,'kingfisher',RIM,18)
        for j in range(7):ball(pt(.26+.08*j,.123,-.003),.0033,'leaf',12,7)
def ends(b):
    # 前端筒瓦在连檐之外出头。瓦当和下方飞椽分别收口。
    rich=b==2;n=(8,18,64)[b]
    if b:
        for offset,ma in ((.0,GLAZE),(-.014,BLUE)):
            r=.068+offset
            rows=[]
            for t in [0,.27,.69,1]:
                rows.append([(r*cos(pi*u),-.117+.235*t,.004+t*.029+r*sin(pi*u)) for u in samples(n//2)])
            grid(rows,ma,uvbox(0,0,.6,.42),flip=offset==0)
    with at(T(0,-.096,.012)@Rx(pi/2)):
        if b:
            rimmed_profile((0,0,0),[(-.029,.064),(.009,.083),(.014,.086),(.046,.086),(.051,.077),(.049,.063),(.038,.057),(.039,.001)],GLAZE,n)
        else:rod((0,0,-.017),(0,0,.041),.077,GLAZE,n)
    if b:
        ring((0,-.147,.012),.071,.0042,'oldgold','xz',n,10 if rich else 4)
        foil_petals((0,-.139,.012),8,.0163,.056,'oldgold',b)
        ball((0,-.15,.012),(.013,.0086,.013),FLARE,n//2,14 if rich else 4)
        if rich:
            ring((0,-.147,.012),.059,.0025,BLUE,'xz',n,8)
            ring((0,-.148,.012),.063,.00115,FLARE,'xz',n,6)
            ring((0,-.15,.012),.0144,.0022,RIM,'xz',36,8)
            for i in range(24):
                a=i*tau/24
                ball((.078*cos(a),-.147,.012+.078*sin(a)),.0027,'leaf',10,6)
            for i in range(8):
                with at(T(0,-.146,.012)@Ry((i+.5)*pi/4)):
                    ball((0,0,.0498),(.0027,.0031,.0049),RIM,12,7)
    drip(b)
def flying_rafter(b):
    rich=b==2;n=(8,14,32)[b]
    with at(T(0,.05,0)@Rx(.052)):
        # 矩形飞子压住圆椽的头部，露出套色封头和木钉。
        carved_block((0,.353,.031),(.102,.865,.072),'vermilion',.009,rich)
        rod((0,.079,-.044),(0,1.512,-.081),.063,'carmine',n//2 if rich else 7)
        if not b:return
        carved_block((0,-.085,.034),(.111,.029,.083),'oldgold',.006,rich)
        carved_block((0,-.103,.034),(.089,.014,.061),'teal',.005,rich)
        rod((0,.031,-.044),(0,.093,-.044),.069,'oldgold',n)
        rod((0,.023,-.044),(0,.031,-.044),.053,'jade',n)
        if rich:
            for sign in (-1,1):
                rod((.041*sign,-.087,.067),(.041*sign,.652,.067),.004,FLARE,5)
            foil_petals((0,.022,-.044),6,.014,.046,RIM,2)
            ring((0,.022,-.044),.049,.0039,'chased','xz',n,5)
            for sign in (-1,1):
                trim([(sign*x,-.113,z+.034) for x,z in ((.004,.001),(.017,.016),(.032,.015),(.035,.002),(.023,-.01),(.017,-.003),(.026,.001))],.0024,RIM,5,3)
            ball((0,-.117,.034),(.017,.009,.017),RIM,10,5)
            ball((0,.014,-.044),(.014,.009,.014),FLARE,10,6)

def brackets(b):
    rich=b==2
    def block(p,size,m,d=.014):carved_block(p,size,m,d,b>0)
    def dou(p,w,h):
        x,y,z=p
        if b==0:
            box(p,(w,w,h),'oldgold');return
        for zz,fw,fh,m in [(-.307,.669,.354,'carmine'),(-.094,.885,.247,'oldgold'),(.175,1.,.419,'teal'),(.421,.933,.147,'chased')]:
            block((x,y,z+zz*h),(w*fw,w*fw,h*fh),m,.006)
    def arm(span,h,offset,depth,m,front):
        # 栱端下缘逐级挑出，中央留缝容纳上层坐斗。
        for s in (-1,1):
            with at(T(0,offset,h)@Rz(0 if s==1 else pi)):
                x=span*.5
                profile=[(0,-.067),(x*.572,-.067),(x*.729,-.041),(x*.771,-.01),(x*.819,.015),(x*.918,.028),(x*.961,.073),(x,.117),(x,.156),(x*.719,.156),(x*.568,.087),(0,.087)]
                t=depth*.5
                edge=[(a,-t,c) for a,c in profile]
                rev=[(a,t,c) for a,c in profile]
                face(edge,m);face(rev,m,flip=True)
                grid([edge+[edge[0]],rev+[rev[0]]],m,sm=False)
                if b:
                    for j in (-1,1):
                        tube([(a,j*(t+.001),c+.021) for a,c in profile[:8]],.009,RIM,5)
                        if rich:
                            trim([(r*x,j*(t+.006),z) for r,z in [(.217,.015),(.429,.031),(.655,.024),(.757,.089),(.914,.101)]],.006,'oldgold',5,4)
                            ball((x*.648,j*(t+.011),.038),(.033,.017,.031),GEM if front else 'coral',9,6)
                if b: dou((.783*x,0,.19),.233,.121)
    GEM='kingfisher'
    dou((0,0,-.51),.525,.247)
    for j in range(3):
        z=-.427+j*.211
        with at(Rz(j*pi/2)):
            arm(.732+j*.342,z,0,.228,'teal' if j!=1 else 'vermilion',True)
            with at(Rz(pi*.5)):
                arm(.763+j*.356,z+.077,0,.197,'carmine' if j!=1 else 'jade',False)
        if b: dou((0,0,z+.196),.304,.157)
    if b:
        for j in range(4):
            with at(Rz(j*pi*.5)):
                with at(T(0,-.389,-.199)@Rx(.229)):
                    block((0,0,0),(.143,.84,.107),'vermilion')
                    block((0,-.441,-.006),(.179,.139,.138),'oldgold')
                    block((0,-.516,-.006),(.14,.035,.103),'jade')
                    if rich:
                        foil_petals((0,-.534,-.006),6,.014,.049,'chased',2)
                        for sign in (-1,1):
                            side=lambda u,v:(sign*.0738,-u,v)
                            trim([side(y,z) for y,z in ((.34,.032),(.226,.012),(.167,-.011),(.112,-.009),(.084,.02),(.115,.031),(.127,.015),(.109,.009))],.0048,'chased',6,4)
                            for z in (-.042,.042):rod(side(.37,z),side(-.029,z),.0046,'oldgold',6)
                        for side in (-1,1):
                            for up in (-1,1):ball((.057*side,-.535,up*.037-.006),.0066,'chased',8,5)
                        ball((0,-.552,-.006),(.018,.008,.018),'coral',10,7)
                if rich:
                    for s in [-1,1]:
                        with at(T(s*.489,-.051,.066)@Ry(s*.039)):
                            block((0,0,.055),(.19,.41,.08),'jade')
                            block((0,0,.121),(.219,.431,.043),'oldgold')
    block((0,0,.284),(1.266,.304,.092),'teal')
    block((0,0,.276),(.315,1.277,.097),'teal')

def wind_bell(b):
    """铜铎的口沿向外翻折，下接空心铎舌、绦绳与小风叶。"""
    rich=b==2;n=(9,18,64)[b]
    if b==0:
        rod((0,0,.011),(0,0,-.393),.022,UNDER,5)
        lathe((0,0,-.454),[(-.159,.159),(-.108,.124),(.079,.087),(.123,.012)],'oldgold',n)
        rod((0,0,-.597),(0,0,-.982),.019,'silk',5,.044)
        return
    ring((0,0,-.038),.054,.0113,'oldgold','xz',n,10 if rich else 6)
    for k in range(5):
        ring((0,0,-.119-.063*k),.042,.0086,GOLD if k%2 else 'oldgold','yz' if k%2==0 else 'xz',n//2+3,10 if rich else 6)
    with at(T(0,0,-.566)):
        rimmed_profile((0,0,0),[(-.14,.183),(-.122,.184),(-.119,.164),(-.083,.136),(-.017,.114),(.061,.101),(.09,.099),(.112,.074),(.134,.037),(.14,.012),(.116,.008),(.087,.062),(.068,.078),(-.026,.095),(-.091,.127),(-.137,.161),(-.14,.183)],'oldgold',n)
        ring((0,0,.148),.038,.011,RIM,'xz',n,7)
        for z,r,d,mat in [(-.133,.181,.009,RIM),(-.098,.147,.006,FLARE),(.064,.101,.007,'chased'),(.089,.096,.005,FLARE)]:
            ring((0,0,z),r,d,mat,'xy',n,6)
        rod((0,0,.141),(0,0,-.317),.014,'brassShadow',10)
        ball((0,0,-.136),(.049,.049,.072),'chased',n//2+2,8)
        if rich:
            # 铎肩与翻唇各落一圈细丝。开口内侧的暗带衬托铜舌。
            for z,r in [(-.121,.162),(-.079,.133),(.052,.102),(.075,.1),(.099,.086)]:
                ring((0,0,z),r,.0026,FLARE,'xy',n,5)
            ring((0,0,-.125),.147,.005,UNDER,'xy',n,5)
            for i in range(12):
                with at(Rz(i*pi/6)):
                    trim([(.011*sin(pi*t),-.024-.067*t,.137-.04*t**1.91) for t in samples(10)],.004,RIM,6,1)
                    for sign in (-1,1):
                        trim([(x*sign,-r,z) for x,r,z in [(0,.105,.038),(.011,.11,.018),(.015,.112,.0),(.009,.117,-.019),(0,.122,-.041)]],.0023,FLARE,5,3)
                        trim([(sign*x,-r,z) for x,r,z in [(.017,.13,-.069),(.031,.122,-.053),(.026,.12,-.043),(.021,.123,-.048)]],.0027,RIM,5,4)
                    ball((0,-.142,-.09),.0058,FLARE,13,8)
                    for s in [-1,1]:
                        trim([(s*x,-r,z) for x,r,z in [(0,.107,.054),(.019,.109,.024),(.03,.112,-.017),(.018,.12,-.038),(0,.139,-.073)]],.0049,'chased',6,4)
                    cabochon((0,-.113,.005),.0109,.0142,'coral' if i%3 else 'kingfisher',RIM,16)
            ring((0,0,-.296),.024,.006,'oldgold','xz',22,6)
            ring((0,0,-.331),.021,.005,'chased','yz',22,6)
        with at(T(0,0,-.351)@Rz(.221)):
            rows=[]
            for t in samples(18 if rich else 6):
                w=.011+.075*sin(t*pi)**.75*(.771-.25*cos(3*pi*t))
                rows.append([(w*u,.042*t*t+.008*u*u,-.264*t) for u in [-1,-.52,0,.52,1]])
            grid(rows,'silk',flip=True)
            for k in (0,2,-1):tube([row[k] for row in rows],.0048 if k else .0051,RIM,6 if rich else 4)
            if rich:
                for k in [-1,1]:
                    for j in range(3,15,3):
                        tube([rows[j-2][2],rows[j-1][2+k],rows[j][2+2*k]],.0023,FLARE,4)
                ball((0,.034,-.268),.018,'oldgold',12,7)
GOLD='chased'
def corner(b):
    # 角梁从檐下探出。卷尾沿垂脊向上回抱，负 Y 为外角方向。
    rich=b==2
    with at(T(0,.285,-.133)@Rx(-.209)):
        carved_block((0,0,0),(.214,.978,.181),'carmine',.018,b)
        carved_block((0,-.479,0),(.237,.126,.217),'oldgold',.017,b)
        carved_block((0,-.547,0),(.189,.033,.174),'jade',.012,b)
        if b:
            foil_petals((0,-.569,0),8,.021,.08,'chased',b)
            cabochon((0,-.587,0),.024,.025,'coral',RIM,20 if rich else 10)
            for s in (-1,1):
                rod((s*.11,-.427,.028),(s*.11,.497,.028),.011,'chased',6)
    paths=[(0,.423,.021),(0,.182,.087),(0,-.053,.175),(0,-.187,.324),(0,-.176,.541),(0,-.069,.597),(0,.013,.543),(0,-.013,.469),(0,-.064,.471)]
    arc=curve(paths,(1,3,7)[b])
    section(arc,lambda t:.124*(1.-.9*t),lambda t:.127*(1.-.94*t),(1,0,0),'oldgold',(5,8,14)[b])
    if b:
        for s in [-1,1]:
            line=[p+V((s*.126*(1.-.9*j/(len(arc)-1)),0,0)) for j,p in enumerate(arc)]
            tube(line,lambda t:.017*(1.-.77*t),'chased',6)
            with at(Rz(s*pi/2)):
                # 覆在角脊两边的叶尖，根部压在脊带内。
                for j in range(4):
                    with at(T(s*(.184-.113*j),-.088,.098+.069*j)@Ry(-s*(.716-.132*j))):
                        petal(.051,.174+.023*j,.026,'teal' if j%2 else 'oldgold','chased',steps=6 if rich else 3,sides=6 if rich else 3)
        if rich:
            for i in range(2,12):
                a=i/12
                pos=arc[round(a*(len(arc)-1))]
                for s in (-1,1):
                    ball(pos+V((s*.124*(1.-.9*a),0,0)),.012,'leaf',9,5)
            ball((0,-.11,.479),(.043,.037,.046),'coral',15,9)
    # 铜铎挂在梁下独立小环。铎身始终铅垂。
    with at(T(0,-.162,-.112)):
        wind_bell(b)

def chiwen(b):
    # 正脊两头以屋面流线归入卷尾。止口压住脊身，眼、鳃、翅片沿曲体单独放样。
    rich=b==2
    stations=[(-.457,.0,.018),(-.309,.0,.093),(-.105,.0,.144),(.083,.0,.272),(.166,.0,.521),(.111,.0,.766),(-.037,0,.881),(-.198,0,.854),(-.241,0,.728),(-.163,0,.664),(-.097,0,.708)]
    path=curve(stations,(1,4,7)[b])
    profile=[(0,.144,.176),(.217,.246,.282),(.342,.19,.214),(.55,.13,.169),(.718,.081,.086),(.907,.047,.052),(1,.013,.014)]
    rows=section(path,lambda t:interp(profile,t)[0],lambda t:interp(profile,t)[1],(0,1,0),'oldgold',(7,13,24)[b])
    ball((-.374,0,.112),(.191,.214,.157),'oldgold',(7,13,22)[b],(4,7,12)[b])
    ball((-.161,0,.283),(.232,.221,.205),'oldgold',(8,14,24)[b],(4,7,14)[b])
    if not b:return
    for i in (0,len(rows[0])//2):
        tube([r[i] for r in rows],lambda t:.031*(1-.76*t),RIM,8)
    for s in (-1,1):
        def pt(x,y,z):return (x,s*y,z)
        with at(T(-.223,s*.186,.328)@Rx(-s*.12)@Rz(pi if s>0 else 0)):
            cabochon((0,0,0),.097,.083,'kingfisher','brassShadow',16 if rich else 9)
            ball((0,-.059,.002),(.039,.023,.055),'lacquer',14,8)
            ball((.015,-.078,.027),.012,'leaf',9,5)
        trim([pt(x,y,z) for x,y,z in [(-.447,.167,.214),(-.358,.206,.317),(-.292,.205,.389),(-.156,.198,.427),(-.042,.186,.497),(.04,.144,.611)]],lambda t:.035*(1-.71*t),RIM,8,5 if rich else 3)
        trim([pt(x,y,z) for x,y,z in [(-.519,.137,.082),(-.412,.209,.072),(-.204,.241,.117),(-.059,.225,.177),(-.037,.226,.26),(-.117,.229,.252),(-.104,.233,.196)]],.018,'brassShadow',7,5 if rich else 3)
        ball(pt(-.488,.119,.198),(.055,.042,.033),'lacquer',12,7)
        if rich:
            for i in range(5):
                j=.049*i
                wick([pt(x,y,z) for x,y,z in [(-.147+j*.47,.211,.137+j),(-.03+j*.781,.214,.129+j),( .104+.576*j,.177,.218+j),(.243+.364*j,.062,.324+j)]],.026,'chased',8,5)
            for i in range(3):
                x=-.309+.064*i
                with at(T(x,s*.216,.102+i*.016)@Ry(-.118)):
                    lathe((0,0,0),[(-.061,.004),(-.031,.022),(0,.029)],'dragonIvory',10)
            for k in range(8):
                for j in range(3):
                    row=rows[round((.4+.032*k+.012*(j%2))*(len(rows)-1))]
                    v=row[(j-1+(0 if s>0 else 12))%24]
                    ball(v,.019-.001*k,'teal' if not (k+j)%3 else 'leaf',9,5)
    for i in range(6 if rich else 3):
        p=(.144+.017*i,0,.272+.091*i)
        with at(T(*p)@Ry(1.311-.137*i)):
            petal(.093,.326-.017*i,.073,'teal','chased',steps=9 if rich else 4,sides=6)
            with at(Rz(pi)):petal(.093,.326-.017*i,.073,'teal','chased',steps=9 if rich else 4,sides=6)
    if rich:
        # 以卷体截面为基准，逐排错开鳞片。鱼鳞贴合回卷的两侧，不在卷尖架空。
        def surface(t,angle,raise_by):
            along=t*(len(path)-1)
            u=min(len(path)-2,int(along))
            center=path[u].lerp(path[u+1],along-u)
            def ring_point(row):
                k=angle*len(row)/tau
                return row[floor(k)%len(row)].lerp(row[(floor(k)+1)%len(row)],k-floor(k))
            hit=ring_point(rows[u]).lerp(ring_point(rows[u+1]),along-u)
            return hit+(hit-center).normalized()*raise_by
        for s in (-1,1):
            def pt(x,y,z):return (x,s*y,z)
            axis=pi if s<0 else 0.
            for r in range(10):
                t0=.293+.0352*r
                for j in range(3+(r%2)):
                    a=axis+s*(.429+.38*j-.19*(r%2))
                    def scale_pos(u,v):
                        delta=(u*2.-1.)*(.99-.34*v**2)
                        return surface(t0+.044*(v-.417*v*delta**2),a+.217*delta,.001+.007*v+.005*sin(pi*u)*sin(pi*v))
                    profile=[[scale_pos(u,v) for u in samples(6)] for v in samples(5)]
                    grid(profile,UNDER if (j+2*r)%5 else 'oldgold',flip=s==-1)
                    tube([scale_pos(u,.937) for u in samples(9)],.00386,RIM,5)
                    if r%3==1:
                        wick([scale_pos(.5,v) for v in samples(5)],.0032,FLARE,5,1)
            # 眼窝压暗，眼皮从眉根挑起，唇边的髭须独立收尖。
            ball(pt(-.231,.211,.331),(.121,.025,.092),UNDER,23,12)
            for d in [-1,1]:
                trim([pt(-.234+.101*cos(t*pi),.222+.022*sin(pi*t),.328+.079*d*sin(pi*t)+.01*cos(pi*t)) for t in samples(21)],lambda t:.013*(.51+.85*sin(pi*t)),RIM,7,1)
            trim([pt(x,y,z) for x,y,z in [(-.346,.201,.354),(-.28,.228,.415),(-.181,.218,.428),(-.097,.197,.457),(-.01,.176,.533),(.039,.155,.626)]],lambda t:.012*(1.-.74*t),FLARE,6,5)
            trim([pt(x,y,z) for x,y,z in [(-.496,.152,.157),(-.481,.164,.19),(-.469,.162,.23),(-.502,.141,.239),(-.532,.104,.213),(-.516,.123,.178),(-.493,.143,.161)]],.0094,RIM,7,5)
            wick([pt(x,y,z) for x,y,z in [(-.494,.138,.119),(-.388,.213,.119),(-.27,.246,.156),(-.197,.241,.216),(-.106,.228,.216),(-.056,.234,.234)]],.018,'chased',7,5)
            for j in range(2):
                z=.218+j*.037
                wick([pt(x,y,c) for x,y,c in [(-.426,.189,z-.034),(-.383,.206,z),(-.342,.213,z+.025),(-.321,.214,z+.051)]],.007,'leaf',6,4)
            for j in range(4):
                start=.419+j*.059
                wick([surface(start+.063*t,axis-s*(.45+.51*sin(pi*t)),.008) for t in samples(12)],.0052,'chased',6,1)
            for d in [-1,1]:
                tube([surface(.322+t*.537,axis+d*(.191+.026*sin(9*pi*t)),.003) for t in samples(51)],lambda t:.0052*(1.-.59*t),FLARE,5)
        tube([row[6] for row in rows],lambda t:.017*(1-.733*t),'leaf',7)
        tube([row[-6] for row in rows],lambda t:.017*(1-.733*t),'chased',7)

def spire(b):
    n=(10,23,48)[b]
    rimmed_profile((0,0,0),[(-.095,.36),(.054,.363),(.088,.294),(.166,.269),(.228,.333),(.283,.358),(.356,.289),(.394,.224),(.48,.21),(.533,.126),(.66,.108),(.724,.164),(.80,.132),(.93,.089),(1.17,.007)],'oldgold',n)
    ball((0,0,.889),.142,'pearl',n,n//2)
    if not b:return
    for z,w in [(.049,.356),(.137,.287),(.263,.362),(.451,.221),(.64,.131),(.773,.162)]:
        ring((0,0,z),w,.021,RIM,'xy',n,7)
    for j in range(12):
        with at(Rz(j*pi/6)):
            with at(T(0,-.255,.078)@Rx(.476)):
                petal(.073,.349,.065,'teal' if j%2 else 'oldgold',RIM,sides=6,steps=8 if b==2 else 4)
            ball((0,-.222,.407),.028,'coral',10,6)
            if b==2:
                trim([(0,-.122,.619),(0,-.167,.686),(0,-.165,.79),(0,-.133,.888)],.014,RIM,6,4)
def ridge_blossom(side):
    """以瓦背中轴为圆心。花瓣四周沉入胎面，沿瓦弧捶出瓣脊，心钉穿过根部。"""
    def place(x,y,lift):
        angle=.674*side+x/.129
        r=.129+lift
        return (r*sin(angle),.501+1.955*y,.026+r*cos(angle))
    for i in range(6):
        theta=i*tau/6
        rows=[]
        for t in (0,.168,.397,.634,.811,.937,1.):
            rise=sin(pi*t)**.671
            dist=.009+.059*t
            width=.0014+.0191*sin(pi*t**1.295)**.641
            arc=[]
            for u in (-1,-.716,0,.716,1):
                x=dist*sin(theta)+u*width*cos(theta)
                y=dist*cos(theta)-u*width*sin(theta)
                lift=-.00144+.0138*rise*(1.-u*u)*(.695+.305*cos(u*pi))
                arc.append(place(x,y,lift))
            rows.append(arc)
        # 分瓣的外缘比细分后的瓦背最低处再沉约千分之一，缩小后也不会离开釉面。
        grid(rows,RIM)
    rows=[]
    for r,h in ((.018,-.0026),(.019,.006),(.015,.013),(.009,.016),(.0007,.017)):
        rows.append([place(r*cos(tau*k/12),r*sin(tau*k/12),h) for k in range(12)])
    shell(rows,FLARE)
    end=len(core.mesh.v)
    core.mesh.poly(list(range(end-12,end)),FLARE)

def ridge_cap(b):
    """垂脊上先铺灰底，再以瓦节相互搭头。截面向外翻起，上覆细金边。"""
    n=(5,10,18)[b]
    def arc(y,r):
        return [(r*cos(a*pi),y,.026+r*sin(a*pi)) for a in samples(n)]
    for t,d,m in [(.0,.129,GLAZE),(.805,.147,UNDER)]:
        grid([arc(t+u*(1.014-t),d) for u in ([0,.45,.883,1.] if b else [0,1.])],m,flip=True)
    if b:
        grid([arc(.789,.128),arc(.805,.147)],UNDER,flip=True)
        grid([arc(1.014,.147),arc(1.014,.123)],UNDER,flip=True)
        for i in (-1,1):
            rod((i*.126,0,.037),(i*.126,1,.037),.012,RIM,7,caps=False)
        tube(arc(.823,.149),.009,FLARE,6)
        if b==2:
            for side in (-1,1):ridge_blossom(side)
def build():
    core.new_collection('05 | 檐口构件与正脊饰')
    for name,fn in [('End',ends),('Lamp',sconce),('Rafter',flying_rafter),('Gong',brackets),('Chime',corner),('Kiss',chiwen),('Crown',spire),('Ridge',ridge_cap)]:
        for b in range(3):
            with batch('Eave_'+name+'_'+str(b)):
                fn(b)
def sconce(b):
    # 沿檐灯盏的火心在原点。背片用双钉固定，托臂绕到盏底。
    n=(7,16,52)[b]
    rimmed_profile((0,0,0),[(-.099,.012),(-.085,.026),(-.081,.037),(-.063,.064),(-.057,.071),(-.042,.075),(-.036,.073),(-.033,.068),(-.045,.063),(-.068,.012)],'brassShadow',n)
    if not b:
        rod((0,0,-.079),(0,.176,-.036),.016,'oldgold',5)
        return
    carved_block((0,.167,-.028),(.085,.022,.107),'brassShadow',.009,b==2)
    tube(curve([(0,.164,-.018),(0,.079,-.089),(0,.018,-.11),(0,0,-.084)],8 if b==2 else 4),.011,'oldgold',10 if b==2 else 6)
    ring((0,0,-.035),.071,.0043,FLARE,'xy',n,10 if b==2 else 6)
    rod((0,0,-.054),(0,0,-.046),.064,'dragonNight',n)
    rod((0,0,-.052),(0,0,-.019),.0064,'charcoal',14,.0048)
    if b==2:
        ring((0,0,-.043),.0744,.0023,'chased','xy',n,7)
        ring((0,0,-.061),.066,.00165,'oldgold','xy',n,7)
        ring((0,0,-.088),.024,.0038,'chased','xy',32,8)
        # 油面在内壁和灯芯旁微微翘起，灯口内侧只有一圈窄亮边。
        rimmed_profile((0,0,0),[(-.041,.064),(-.0444,.061),(-.045,.056),
            (-.045,.012),(-.0442,.008),(-.041,.006)],'pupil',n)
        for i in range(3):
            tube([(.0039*cos(i*tau/3+4*t),.0039*sin(i*tau/3+4*t),-.044+.025*t) for t in samples(11)],.0021,'straw',6)
        for j in (-1,1):
            ball((0,.154,-.033+.031*j),.0086,'chased',18,10)
            ring((0,.155,-.033+.031*j),.011,.0019,'oldgold','xz',24,6)
            trim([(j*.021,.164,-.023),(.042*j,.127,-.058),(.04*j,.078,-.066),
                (.026*j,.025,-.078),(.009*j,.005,-.091)],.0037,'chased',8,6)
            trim([(j*.038,.091,-.062),(j*.037,.105,-.047),(j*.033,.086,-.034),
                (j*.028,.079,-.042),(j*.031,.088,-.045)],.0028,RIM,7,5)
        for j in range(12):
            with at(Rz(j*tau/12)):
                # 随盏肚而张开的錾刻莲瓣，背面和盏壁相交，正面留出脊线。
                rows=[]
                for t in samples(11):
                    z=-.087+.0389*t
                    r=interp([(-.087,.025),(-.081,.037),(-.063,.064),(-.057,.071),(-.0481,.074)],z)[0]
                    width=.27*sin(pi*t**1.46)**.79
                    rows.append([((r+.001)*sin(u*width),-(r+.001+.0041*sin(t*pi)*(1.-u*u))*cos(u*width),z) for u in [-1.,-.66,-.32,0,.32,.66,1.]])
                grid(rows,'oldgold')
                wick([row[3] for row in rows],.00144,'chased',6,1)
                ball((0,-.075,-.0488),.0025,FLARE,11,7)
