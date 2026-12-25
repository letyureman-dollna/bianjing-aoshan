"""草把戏龙的彩扎龙首。吻、颌、眼、鼻与鹿角分别放样，头颊由连续体面过渡。"""
from dragon_ridges import *
from mathutils.bvhtree import BVHTree

def face_bone(s):
    body=Clay(.0232)
    body.oval((0,.238,.174),(1.019,1.356,1.062),.139)
    body.oval((0,-.364,.36),(.985,.962,.883),.208)
    body.oval((0,-.956,.346),(.674,.688,.577),.224)
    body.oval((0,-1.48,.191),(.535,.667,.389),.161)
    for d in (-1,1):
        body.oval((d*.73,-.238,.104),(.397,.666,.463),.164)
        body.oval((d*.77,-.587,.548),(.391,.484,.482),.127)
        body.oval((d*.584,.156,.889),(.44,.618,.421),.131)
        body.bone((d*.317,-1.164,.814),(d*.836,-.594,1.036),.233,.226,.127)
        body.bone((d*.335,-1.661,.365),(d*.872,-.42,.167),.227,.256,.135)
        body.oval((d*.816,-.927,.666),(.417,.43,.373),-.058)
    n0=len(core.mesh.v);f0=len(core.mesh.f)
    local=body.finish(JADE if s<0 else SEA,rounds=3)
    tree=BVHTree.FromPolygons(local.tolist(),[[i-n0 for i in f] for f in core.mesh.f[f0:]])
    def surface(x,y,z=.157,axis=2,rise=.022):
        start=V((x,y,z));v=V((0,0,0))
        v[axis]=1 if start[axis]>=0 else -1
        p,n,*_=tree.ray_cast(start+v*3,-v,7.)
        return p+n*rise if p else start
    # 额鳞贴合双眉间的骨棱，三道镶线从鼻梁向后分开。
    for k in range(5):
        y0=-1.277+.37*k
        r=.217+.023*k
        rows=[]
        for t in samples(7):
            row=[]
            for u in samples(12):
                a=2*u-1
                x=a*r*(.724+.257*sin(t*pi)+.019*t)
                y=y0+t*(.29+.179*(1.-abs(a)**1.566))+.094*a*a
                row.append(surface(x,y,.91,2,.021+.043*sin(t*pi*.677)*cos(a*1.547)+.021*t))
            rows.append(row)
        grid(rows,TILE,medallion(0 if k%2==0 else 1))
        edge(rows[-1],.014,'leaf')
        edge([row[6] for row in rows],.012,'chased')
    for d in (-1,1):
        taper([surface(d*(.222+.146*t+.048*sin(pi*t)),-1.322+1.774*t,.972,2,.041) for t in samples(31)],.026,HORN,7,1)
        # 颊鳞贴着面部曲面排列。
        for j in range(4):
            for k in range(5-j//2):
                rows=[];z0=.302-j*.192
                for t in samples(4):
                    row=[]
                    for u in samples(7):
                        a=2*u-1
                        y=-.745+k*.258+.129*(j%2)+(.262+.126*sqrt(max(0,1-a*a)))*t
                        z=z0+.133*a-.059*cos(pi*t)-.086*(k/5)**2+.057*k
                        row.append(surface(d*.78,y,z,0,.009+.031*t*(1-a*a)+.012*t))
                    rows.append(row)
                grid(rows,TILE,medallion((k+j)%2),flip=d>0)
                taper(rows[-1],.012,FOIL,5,1)

    for d in (-1,1):
        # 眼角的卷草沿颧面压丝，从外眦下方向鼻翼回卷。
        scrolls=[
            [(.836,.132),(.676,.102),(.594,.15),(.579,.214),(.62,.242),(.664,.221),(.654,.188),(.63,.187)],
            [(.636,.088),(.547,.139),(.548,.235),(.513,.279),(.447,.274),(.421,.222),(.454,.195),(.477,.217)],
            [(.476,.286),(.459,.339),(.481,.403),(.519,.423),(.557,.389),(.535,.353),(.508,.367)],
            [(.576,.283),(.628,.26),(.713,.268),(.77,.283)]]
        for k,sketch in enumerate(scrolls):
            path=[surface(d*p.x,-1,p.z,1,.009) for p in curve([(x,0,z) for x,z in sketch],6)]
            taper(path,.0126 if k<2 else .0098,'chased' if k!=3 else 'leaf',7,1)
            end=path[-1]
            ball(end,.014 if k<2 else .01,FOIL if k!=2 else RED,10,6)
        for i in range(3):
            ps=reflected([(.133,-1.56,.797),(.168,-1.571,.617),(.27,-1.563,.529),(.327,-1.547,.574),(.339,-1.495,.642),(.29,-1.483,.662),(.287,-1.469,.628)],d)
            path=[surface(p.x-.043*d*i,-1,p.z+.057*i,1,.021-.006*i) for p in curve(ps,5)]
            taper(path,.033 if i==0 else .015,'chased' if i==0 else 'leaf',6,1)
        for k in range(3):
            pts=reflected([(.456,-1.06,.262),(.963,-.87,.236),(1.226,-.41,.339),(1.298,-.201,.643),(1.271,.102,.757)],d)
            taper([p+V((.018*k*d,.018*k,-.089*k)) for p in pts],.039 if not k else .018,FOIL if k<2 else HORN,9,5)
    # 额心如意牌。
    P=surface(0,-1,.955,1,.047)
    with at(T(*P)@Rx(-.676)):
        for d in (-1,1):
            path=reflected([(0,0,-.184),(.118,-.014,-.057),(.166,-.025,.073),(.064,-.017,.157),(0,0,.243)],d)
            shoot(path,.037,'chased',8,5,.053,.077)
        cabochon((0,-.034,.025),.111,.155,'coral' if s<0 else 'kingfisher','leaf',20)

def iris(s,d):
    # 凸起的琉璃瞳面与眼睑、眉额的体积相互独立。
    with at(T(.779*d,-.884,.658)@Rz(d*.74)@Rx(.083)@Ry(-.114*d)):
        ball((0,.05,.01),(.451,.289,.398),NOIR,36,21)
        ball((0,-.068,0),(.378,.279,.334),'dragonEyeWhite',56,32)
        for index,(w,h,z,mat) in enumerate([(.434,.365,-.018,RUST),(.414,.346,-.052,FOIL),(.387,.331,-.091,'indianInk'),(.382,.326,-.108,HORN)]):
            ps=[]
            for t in samples(48):
                a=t*tau
                ps.append((w*cos(a),z-.014*sin(a+.51),h*sin(a)+.031*d*cos(a)))
            tube(ps,(.054,.037,.026,.014)[index],mat,9)
        # 微向内收的瞳孔，左右两首的视线高低略有区别。
        with at(T(-.035*d,-.033,.004-.018*s)@Rz(-.096*d)@Rx(.067)):
            def lens(r):return -.2-.146*sqrt(max(0,1-(r/.292)**2))
            radius=.271
            rows=[]
            for u in samples(19):
                r=radius*max(.0008,u)
                rows.append([(r*cos(t*tau),lens(r),r*sin(t*tau)) for t in samples(80)])
            grid(rows,'dragonIris',lambda u,v:medallion(3)(.5+.499*v*cos(tau*u),.5+.499*v*sin(tau*u)),flip=True)
            ring((0,lens(radius),0),radius,.012,'indianInk','xz',80,10)
            ball((-.013*d,-.336,-.007),(.116,.041,.13),'dragonPupil',48,26)
            ring((0,lens(.118)-.005,0),.118,.005,'brassShadow','xz',56,6)
            for x,z,r in [(-.064,.087,.029),(-.012,.136,.009),(.124,-.139,.006)]:
                y=lens(sqrt(x*x+z*z))-(.026 if r>.028 else .009)
                ball((x,y,z),(r,r*.51,r*.873),'flame' if r>.028 else BEAD,14,8)
        lower=[(-.352*d,-.113,-.092),(-.248*d,-.079,-.282),(.042*d,-.083,-.36),(.313*d,-.093,-.213),(.431*d,-.032,-.084)]
        taper(lower,.056,SEA,13,9)
        taper([V(p)+V((0,-.049,-.016)) for p in lower],.017,HORN,7,7)
        upper=[(-.405*d,-.066,.053),(-.289*d,-.125,.177),(.008*d,-.172,.301),(.277*d,-.133,.304),(.44*d,-.085,.186)]
        taper(upper,.093,'indianInk',15,9)
        taper([V(p)+V((0,-.067,.031)) for p in upper],.059,FOIL,16,8)
        # 抹金眼线与乌边留出一线深色，贴近琉璃眼白。
        outer=[(-.382*d,-.114,-.048),(-.231*d,-.147,-.258),(.015*d,-.136,-.321),(.261*d,-.136,-.198),(.372*d,-.138,-.047)]
        taper(outer,.021,'indianInk',9,9)
        taper([V(p)+V((0,-.012,-.017)) for p in outer],.014,FOIL,9,9)

def loft(profile,mat,steps=48,facets=40):
    def skin(q,a,raiseby=0):
        w,lo,hi=interp(profile,q);z=(hi+lo)/2
        def smooth(x):return (1 if x>0 else -1)*abs(x)**.815
        x=cos(a);h=sin(a)
        return V(((w+raiseby)*smooth(x),-q,z+((hi-lo)*.5+raiseby)*smooth(h)))
    shell([[skin(q,tau*j/facets) for j in range(facets)] for q in np.linspace(profile[0][0],profile[-1][0],steps)],mat)
    cap=profile[-1][0]
    ringPts=[skin(cap,tau*j/facets) for j in range(facets)]
    mid=sum(ringPts,V((0,0,0)))/facets+V((0,-.003,0))
    shell([ringPts,[p.lerp(mid,.999) for p in ringPts]],mat)
    return skin
def muzzle():
    upper=[(.44,.718,-.263,.45),(.816,.727,-.191,.511),(1.131,.654,-.129,.516),(1.462,.582,-.077,.557),(1.818,.611,-.036,.481),(2.172,.621,-.085,.5),(2.396,.548,-.079,.497),(2.571,.382,.018,.421),(2.684,.024,.12,.18)]
    lower=[(.335,.579,-.542,.121),(.658,.609,-.627,-.253),(.846,.627,-.71,-.339),(1.07,.536,-.75,-.468),(1.533,.518,-.929,-.599),(1.927,.474,-1.023,-.671),(2.116,.481,-1.009,-.651),(2.282,.439,-.917,-.566),(2.401,.299,-.779,-.473),(2.438,.038,-.632,-.546)]
    def down(p):
        return [(u,w,low-min(.15,max(0,.207*(u-.744))),high-min(.15,max(0,.207*(u-.744)))) for u,w,low,high in p]
    lower=down(lower)
    top=loft(upper,FOIL)
    mandible=loft(lower,SEA)
    throat=[(.187,.541,-.658,.381),(.78,.672,-.581,.24),(1.04,.49,-.528,.203),(1.294,.399,-.68,.036),(1.409,.178,-.576,-.05)]
    loft(throat,NOIR,24,26)
    # 牙床、舌、腭纹。唇缘和颌骨在口角向后汇合。
    gum=[(.571,.444,-.357,.026),(.848,.597,-.319,.04),(1.103,.536,-.207,.018),(1.535,.456,-.186,.074),(1.879,.477,-.151,.073),(2.22,.525,-.204,.097),(2.463,.384,-.159,.157),(2.511,.008,-.081,.057)]
    inner=[(.592,.482,-.618,-.201),(.863,.546,-.614,-.291),(1.466,.446,-.787,-.512),(1.943,.418,-.921,-.612),(2.157,.393,-.916,-.555),(2.294,.301,-.831,-.51),(2.369,.021,-.668,-.56)]
    inner=down(inner)
    loft(gum,'dragonLacquer',33,24)
    loft(inner,'dragonLacquer',33,24)
    for k in range(6):
        q=1.3+.148*k;l=interp(gum,q)[1];w=.36-.031*sin(k)
        edge([V(((t*2-1)*w,-q+.029*sin(pi*t),l+.042*(1-sin(pi*t)))) for t in samples(12)],.025,NOIR,6)
    path=curve([(0,-.861,-.307),(.019,-1.274,-.415),(-.037,-1.677,-.476),(.082,-1.996,-.636),(.054,-2.321,-.504),(-.013,-2.482,-.354)],6)
    tongue=section(path,lambda f:.018+.306*(1-f)**.657,lambda f:.009+.145*(1-f)**.661,(1,0,0),'rouge',17,flutes=lambda t,a:1+.065*cos(a*4-pi))
    taper([row[4] for row in tongue],.014,'cinnabar',6,1)
    for d in (-1,1):
        def trim_face(skin,qs,qf,a,r,col,f):
            p=[skin(mix(qs,qf,t),a if d==1 else pi-a,.012) for t in samples(34)]
            taper(p,r,col,f,1)
        for a,r,col in [(-.634,.077,RED),(-.598,.058,RUST),(-.539,.033,HORN),(.023,.012,HORN)]:
            trim_face(top,.798,2.666,a,r,col,9)
        for a,r,col in [(.653,.061,'dragonLacquer'),(.548,.039,FOIL),(.473,.023,HORN),(-.395,.026,RUST)]:
            trim_face(mandible,.676,2.427,a,r,col,9)
        # 唇线里侧连续包覆牙根，前端顺着颌面收口。
        rows=[]
        for u in samples(45):
            q=.793+u*1.625
            x,z0,z1=interp(gum,q)
            row=[V(((x-.038+.058*sin(pi*t))*d,-q,z0-.022+t*.233)) for t in samples(6)]
            rows.append(row)
        grid(rows,RED,flip=d>0)
        taper([row[0] for row in rows],.038,RED,8,1)
        taper([row[4] for row in rows],.022,'chased',8,1)
        # 犬齿下拢，前后齿列的斜率分别取随口角、趋向颌心。
        for j,q in enumerate([1.056,1.222,1.374,1.522,1.706,1.912,2.119,2.336]):
            x,low,high=interp(gum,q)
            canine=j in (4,6)
            r=.097 if canine else .063
            h=.473 if j==6 else .346 if j==4 else .105+.046*sin(j*.819)**2
            tipdir=.121 if j==6 else -.031
            P=V((d*(x-.048),-q,low+.006))
            ball(P,(r*1.21,r*1.23,r*.873),'cinnabar',13,8)
            barb([P+V((0.,0.,.014)),P+V((.026*d,-.02,-h*.367)),P+V((.01*d,tipdir*.23,-h*.817)),P+V((-.046*d,tipdir,-h))],r,TUSK,18 if canine else 10,5 if canine else 3)
        for j,q in enumerate([1.079,1.246,1.481,1.618,1.815,2.,2.196]):
            x,low,high=interp(inner,q)
            h=.292 if j in (4,6) else .144 if j>1 else .099
            p=V((d*(x-.013),-q,high-.006))
            barb([p-V((0,0,.032)),p+V((.008*d,-.018,h*.51)),p+V((-.023*d,.081,h))],.072 if h>.2 else .053,TUSK,11,4)
        for j in range(3):
            x=(.069+j*.141)*d
            y=-2.442+.236*x*x
            barb([(x,y,.01),(x,y-.031,-.123),(x*.924,y+.036,-.211)],.064,TUSK,11,5)
        for j in range(2):
            x=(.079+.138*j)*d
            barb([(x,-2.173,-.824),(x,-2.203,-.667),(x*.99,-2.17,-.525)],.071,TUSK,11,5)
        # 髭根隐入吻端，唇侧的凸点向鼻梁收拢。
        for i in range(4):
            for j in range(2):
                q=1.335+i*.17-.053*j
                a=.31*j-.062
                p=top(q,a if d==1 else pi-a,.004)
                ball(p,(.039,.039,.031),RUST,10,6)
                ball(p+V((d*.028,-.004,.009)),.014,'leaf',7,4)
        p=reflected([(.427,-1.081,.396),(.516,-1.333,.431),(.547,-1.544,.358),(.581,-1.796,.368),(.467,-1.974,.474)],d)
        taper(p,.078,JADE,10,5);taper([q+V((d*.048,0,.04)) for q in p],.026,'leaf',6,6)
    # 曲线向上翻卷，收束在颏部正面。
    for k,ma in enumerate((RED,FOIL)):
        ps=[]
        for t in np.linspace(-1.,1.,53):
            q=2.432-.412*t*t
            a=.554+.86*(1-abs(t))-.176*k
            ps.append(mandible(q,a if t>0 else pi-a,.027))
        taper(ps,.051 if not k else .017,ma,9,1)
    return top,mandible

def nose():
    # 两个斜向鼻孔沿外翻的鼻翼向内收小，保留完整的鼻腔暗部。
    cap=Clay(.014)
    cap.oval((0,-2.27,.388),(.669,.432,.308),.087)
    cap.oval((0,-1.909,.499),(.327,.502,.182),.094)
    cap.oval((0,-2.556,.326),(.276,.148,.212),.068)
    for d in (-1,1):
        cap.oval((d*.344,-2.362,.489),(.361,.367,.318),.118)
        cap.oval((d*.537,-2.286,.335),(.223,.272,.198),.116)
    for d in (-1,1):
        cap.oval((d*.384,-2.627,.663),(.186,.19,.174),-.026)
    n0=len(core.mesh.v);f0=len(core.mesh.f)
    local=cap.finish(RUST)
    tree=BVHTree.FromPolygons(local.tolist(),[[i-n0 for i in f] for f in core.mesh.f[f0:]])
    def onskin(pts):
        path=[]
        for p in curve(pts,6):
            p,n,*_=tree.find_nearest(p)
            path.append(p+n*.014)
        return path
    for d in (-1,1):
        with at(T(.38*d,-2.592,.641)@Rz(d*.276)@Rx(-.588)@Ry(-.339*d)):
            ringlets=[]
            for i,(r,y) in enumerate([(.039,.171),(.113,.128),(.157,.049),(.157,.004),(.17,-.009),(.192,.007),(.224,.068)]):
                ringlets.append([V((r*cos(t*tau)*(1+.146*sin(t*tau)),y+.024*cos(t*tau),r*.843*sin(t*tau))) for t in samples(32)])
            grid(ringlets[:5],NOIR)
            grid(ringlets[4:],FOIL)
            ball((0,.109,-.049),(.147,.066,.14),'indianInk',17,9)
            tube(ringlets[4],.021,FOIL,10)
            taper(ringlets[5][:18],.019,'leaf',6,1)
        taper(onskin(reflected([(.142,-2.624,.436),(.324,-2.652,.329),(.567,-2.571,.358),(.742,-2.339,.367),(.712,-2.123,.459),(.575,-2.051,.517)],d)),.043,FOIL,9,1)
        taper(onskin(reflected([(.025,-2.711,.303),(.069,-2.662,.514),(.124,-2.548,.681),(.173,-2.305,.765),(.181,-2.014,.658),(.111,-1.732,.646)],d)),.026,HORN,8,1)
    taper(onskin([(0,-2.69,.262),(0,-2.682,.476),(0,-2.355,.703),(0,-1.963,.69),(0,-1.426,.599) ]),.048,'chased',9,1)

def crown(d,s):
    cheek=V((.82*d,-.556,.241))
    # 眉头下压，尾梢向上分成三缕。
    for k in range(3):
        path=[(.204+.066*k,-1.224+.039*k,.772+.126*k),(.44+.097*k,-1.28+.108*k,.996+.13*k),(.774+.093*k,-1.102+.122*k,1.107+.111*k),
          (1.173+.044*k,-.758+.184*k,1.158+.093*k),(1.404-.035*k,-.382+.148*k,1.384+.052*k),(1.512-.064*k,-.217+.11*k,1.609+.116*k)]
        ripple(reflected(path,d),(.179,.139,.099)[k],(RED,FIN,JADE)[k],(.49*d,-.816,.271),.678,HORN,k)
    # 须眉之间的一道翻云纹。
    path=[(.381,-1.391,.974),(.223,-1.432,.853),(.163,-1.441,.852),(.107,-1.39,.942),(.16,-1.392,1.031),(.227,-1.364,1.043)]
    ripple(reflected(path,d),.093,RED,(.21*d,-1,.2),.866,HORN,1,True,5)
    for k in range(2):
        p=reflected([(.553,-1.163,.333-.071*k),(.817,-1.085,.239-.087*k),(1.064,-.791,.26-.076*k),(1.224,-.496,.377-.072*k),(1.289,-.189,.593-.097*k)],d)
        plume(p,.092 if k==0 else .067,FOIL if k==0 else RED,(d,-.6,0))
    for i in range(4):
        t=i/3
        start=(.645+.141*t,-1.033+.323*t,.063-.184*t)
        points=[start,(1.025+.093*t,-.773+.176*t,.041-.256*t),(1.317+.151*t,-.353+.089*t,.093-.36*t),
          (1.426+.219*t,.031+.386*t,.374-.715*t),(1.617+.197*t,.252+.481*t,.442-.904*t),(1.641+.102*t,.634+.46*t,.777-1.112*t)]
        ripple(reflected(points,d),.174-.011*i,[JADE,FOIL,RED,SEA][i],(.646*d,-.73,.199),.619,HORN,i,False,7)

def mask(s=-1,base=False):
    face_bone(s)
    muzzle();nose()
    for d in [-1,1]:
        iris(s,d);crown(d,s)
    if not base:
        from dragon_hair import crest
        crest(s)
