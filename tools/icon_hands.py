"""手部和出水口。出水孔中心由场景水路确定，掌骨、指节、覆甲及套筒围绕该中心线建模。"""
from icon_forms import *
from icon_clay import Clay
from icon_robes import silk_tones,edge

def bangle(mid,axis,r,gem):
    axis=unit(axis)
    x=unit(axis.orthogonal());y=axis.cross(x)
    for z,w,m in [(-.057,.009,'leaf'),(-.033,.019,'chased'),(0,.021,'brassShadow'),(.032,.019,'chased'),(.054,.008,'leaf')]:
        pts=[mid+z*axis+r*(x*cos(t*tau)+y*sin(t*tau)) for t in samples(32)]
        tube(pts,w,m,7)
    rod(mid-axis*.055,mid+axis*.055,r,'chased',24,caps=False)
    for j in range(18):
        a=tau*j/18
        q=mid+(r+.018)*(x*cos(a)+y*sin(a))
        ball(q,.0187,'ricePearl' if j%3 else gem,8,5)
def nails(path,normal,rad,q=.808):
    p=bylen(path,q)
    axis=unit(bylen(path,q+.061)-bylen(path,q-.061))
    x=unit(axis.cross(V(normal)));y=unit(x.cross(axis))
    # 指甲向指尖渐窄，弯度略大于指背。
    rows=[]
    for t in samples(11):
        w=rad*.644*(sin(pi*(.026+t*.952))**.35)
        origin=p+axis*((t-.43)*rad*1.85)
        rows.append([origin+x*(2*u-1)*w+y*rad*(1.018-.19*(2*u-1)**2-.093*(t-.186)**2+.048*sin(pi*t)) for u in samples(8)])
    grid(rows,'nail')
def open_hand(s,wrist,v,side):
    up=unit(v.cross(side));u=unit(side)
    def local(t,across,z=0):
        return wrist+v*t+u*across+up*z
    clay=Clay(.0058)
    axes=(u,unit(v),up)
    clay.bone(local(-.202,0),local(.036,0),.101,.084,.014)
    clay.oval(local(.128,-s*.016),(.139,.166,.078),.048,axes)
    clay.oval(local(.206,-s*.026),(.171,.112,.065),.035,axes)
    clay.oval(local(.125,s*.081,-.028),(.077,.131,.063),.034,axes)
    tips=[]
    for j in range(5):
        n=(j-2)/2
        root=wrist+v*.221+side*.148*n
        end=root+v*(.34-.081*n*n)+side*.112*n+V((0,0,.068*n*n))
        target=end+v*.036
        tips.append(webloc(target))
        thumb=n==s;pinky=n==-s
        r=.052 if thumb else .039 if pinky else .0446 if n else .0452
        if thumb:
            path=curve([local(.008,.055*s,-.018),local(.087,.131*s,-.03),local(.187,.204*s,-.043),local(.318,.264*s,-.024),local(.419,.279*s,.017),end-v*.028,end+v*.005],4)
        else:
            tipBias=-.033 if pinky else .011
            path=curve([root-v*.071-side*.009*s,root+up*tipBias,
              root.lerp(end,.277)+up*(.054-.063*abs(n))-.014*s*u,
              root.lerp(end,.555)+up*(.064-.057*abs(n))-.009*s*u,
              root.lerp(end,.779)+up*(.032-.019*abs(n)),end],5)
        for k in range(4):
            path[-1-k]=end-v*(.022+.012*k)+up*.009*(k/3)**2

        def radius(t):
            value=r*(1.112-.327*t+.079*exp(-((t-.532)/.074)**2)+.066*exp(-((t-.747)/.061)**2))
            return mix(value,min(.036,value),clamp((t-.798)/.111))
        clay.chain(path,radius,lambda t:.019*exp(-(t/.324)**2)+.004,2)
        if not thumb:
            # 掌背顺着伸肌腱轻微抬起，避免四处孤立突起。
            clay.bone(local(.052,n*.072-.012*s,.027),path[8],.039,.043 if not pinky else .033,.026)
        nails(path,up,radius(.731),.794 if thumb else .813)
        if not thumb:
            for k in [13,18]:
                a=path[k];axis=unit(path[k+1]-path[k-1])
                cross=unit(axis.cross(u))
                w=radius(k/(len(path)-1))
                wick([a+cross*w*(.982*cos(t))+.973*u*w*sin(t) for t in (-.61,-.293,0,.249,.62)],.00126,'warmClay',4,2)
        # 覆指金箍下有内壁，中心与射流模拟出口严格重合。
        radius=.043 if not pinky else .039
        for a,b,k,l,m in [(-.026,-.018,.939,1.019,'chased'),(-.018,.019,1.019,1.01,'brassShadow'),(.019,.035,1.042,1.,'chased')]:
            rod(end+a*v,end+b*v,k*radius,m,16,l*radius,False)
        for t in (-.021,-.006,.021,.034):
            tube([end+t*v+radius*(u*cos(f*tau)+up*sin(f*tau)) for f in samples(18)],.00294,'leaf',5)
        ringrows=[[end+off*v+radius*mult*(u*cos(i*tau/16)+up*sin(i*tau/16)) for i in range(16)] for off,mult in [(.035,.995),(.035,.677),(.03,.647),(.01,.647)]]
        shell(ringrows,'leaf')
        rod(end+v*.03,end+v*.032,radius*.676,'sable',16)
    clay.finish('whiteClay')
    bangle(wrist-.053*v,v,.11,'kingfisher' if s<0 else 'coral')
    return tips

def mudra(s,origin):
    main,contrast,plain,gem=silk_tones(s)
    # 手掌朝向灯街。左像展掌，右像两指相对、其余微曲。
    with at(T(*origin)@Rz(s*.199)@Ry(-s*.259)@Rx(.097)):
        clay=Clay(.0053)
        clay.bone((0,.028,-.19),(0,0,.032),.102,.082,.019)
        clay.oval((s*.006,-.003,.099),(.104,.067,.141),.029)
        clay.oval((s*.005,0,.17),(.14,.061,.09),.028)
        clay.oval((-.053*s,-.036,.085),(.062,.043,.084),.024)
        bangle(V((0,0,-.054)),(0,-.151,1),.097,gem)
        for j in range(4):
            x=-.093+.0617*j
            h=[.239,.271,.246,.187][j]*(.91 if s>0 else 1)
            tilt=[-.023,-.007,.021,.049][j]
            curveDown=[.057,.066,.111,.12][j]*(1.699 if s>0 else .736)
            if j==0 and s>0:
                pts=[(-.085,.004,.193),(-.102,-.029,.277),(-.121,-.095,.306),(-.124,-.153,.309),(-.102,-.196,.273)]
            else:
                f=.005+.061*(j==3)
                pts=[(x,.003,.154),(x,.001,.232-f*.26),(x+tilt*.576,-.16*curveDown,.209+h*.391),
                     (x+tilt,-.49*curveDown,.214+h*.737),(x+tilt*.94,-curveDown,.203+h-f*.17)]
            finger=curve([(s*a,b,c) for a,b,c in pts],5)
            r=[.031,.0317,.03,.0269][j]
            width=lambda t:r*(1.061-.245*t+.076*exp(-((t-.486)/.061)**2)+.054*exp(-((t-.753)/.061)**2))
            clay.chain(finger,width,lambda t:.014*exp(-(t/.212)**2)+.003,2)
            nails(finger,(0,1,.052),width(.824))
        thumb=[(-.034,-.029,.011),(-.087,-.04,.072),(-.142,-.051,.138),(-.175,-.065,.214),(-.179,-.083,.263)] if s<0 else [(-.034,-.019,.008),(-.089,-.043,.089),(-.137,-.107,.149),(-.138,-.159,.224),(-.105,-.197,.262)]
        path=curve([(s*a,b,c) for a,b,c in thumb],5)
        clay.chain(path,lambda t:.046-.014*t,lambda t:.022*(1-t)+.0025,2)
        clay.finish('whiteClay')
        nails(path,(-s,0,0),.034)
        # 掌心的刻线绕过拇指球。
        for pts in [[(-.093,-.055,.184),(-.026,-.063,.161),(.025,-.066,.164),(.093,-.051,.194)],
                    [(-.072,-.059,.164),(-.027,-.068,.133),(-.035,-.075,.074),(-.067,-.058,.036)]]:
            wick([(x*s,y,z) for x,y,z in pts],.0016,'warmClay',5,4)

def sleeve(path,widths,tile,ref,drop,accent,closed=False,slices=9):
    """宽袖按重力下垂，袖里、袖缘和滚边分开。"""
    ps=curve(path,slices)
    def r(t):return interp(widths,t)[0]
    def drape(t,a):
        return 1+.047*sin(6*a+t*4.6)+.039*cos(9*a-t*3.4)+.029*sin(13*a+9.479*t)+.069*sin(17*t+1.04*sin(a))
    rows=section(ps,r,lambda t:r(t)*(1+.126*sin(t*pi)),ref,'kasaya',48,repp(tile,2,.018,.962),shift=lambda t:(0,0,-drop(t)),flutes=drape)
    for j in [len(rows)-6,len(rows)-3,len(rows)-1]:
        edge(rows[j],.009 if j==len(rows)-3 else .015,'chased' if j!=len(rows)-3 else 'leaf')
    edge(rows[3],.011,'chased')
    rim=[[V(p).lerp(sum(rows[z],V((0,0,0)))/len(rows[z]),-.023) for p in rows[z]] for z in range(len(rows)-6,len(rows))]
    shell(rim,'kasaya',repp(accent,3,.204,.157))
    end=V(ps[-1])
    shell([rows[-1],[p.lerp(end,.326) for p in rows[-1]],[p.lerp(end,.763) for p in rows[-1]]],'brassShadow')
    if not closed:
        edge([p.lerp(end,.103) for p in rows[-1]],.01,'leaf')
    return rows
def arms(s,elbow):
    main,contrast,plain,gem=silk_tones(s)
    for d in (-1,1):
        # 披帛在背后翻转，带身保留纵褶和金线锁边。
        pts=[(.351,.211,1.624),(.708,.221,1.635),(1.19,.203,1.966),(1.721,.209,2.168),
             (2.032,.255,1.864),(1.923,.45,1.192),(2.161,.502,.638),(2.764,.674,.724),(3.258,.689,1.025),(3.707,.774,.906)]
        t1=[(x*d,y+.097*d*s,z+(x-.583)*.063*d*s) for x,y,z in pts]
        rows=streamer(t1,lambda t:(.179+.165*sin(pi*t)**.672)*(.948+.14*cos(t*12)),contrast if d==s else main,'chased',1.264,10,8,flair=.824)
        streamer([(d*x,y+.041,z-.126+.148*sin(x*4.57)) for x,y,z in pts],lambda t:.078+.057*sin(t*4),2,'chased',1.576,6,7,True,flair=.81)
        # 披帛下部向后环，不切断手腕轮廓。
        arc=[(.361,.189,1.381),(.871,.024,.817),(1.36,.108,.346),(1.712,.198,.406),(2.157,.477,.953),(2.509,.636,.867)]
        streamer([(d*x,y,z) for x,y,z in arc],lambda t:.139+.061*sin(4.99*t),3 if d==s else contrast,'chased',.897,6,6,True,flair=.463)
    innerPath=[(-s*.363,0,1.636),(-s*.524,-.074,1.633),(-s*.753,-.204,1.562),(-s*.953,-.424,1.444),tuple(elbow)]
    sleeve(innerPath,[(0,.111),(.274,.236),(.526,.247),(.762,.281),(.904,.289),(1,.259)],main,(0,-1,0),lambda t:.037+.086*t,3,True)
    # 外手抬至胸前，绸袖在肘下堆叠。
    origin=V((s*.698,-.657,1.569))
    outer=[(s*.376,0,1.612),(s*.669,-.022,1.547),(s*.892,-.11,1.243),(s*.943,-.257,1.071),
           (s*.911,-.399,1.061),(s*.786,-.536,1.237),tuple(origin+V((s*.047,.024,-.14)))]
    sleeve(outer,[(0,.168),(.19,.221),(.403,.253),(.52,.293),(.621,.291),(.789,.235),(1,.192)],main,(1,.11,0),lambda t:.164*sin(t*pi)**1.743+.013,3)
    path=curve([outer[-2],outer[-1],origin],6)
    section(path,lambda t:.129-.037*t,lambda t:.131-.044*t,(1,0,0),'whiteClay',19)
    mudra(s,origin)
    for d in (-1,1):
        with at(T(.612*d,-.312,1.626)@Rz(d*.441)@Ry(.394*d)):
            rosette((0,0,0),.137,gem,'chased',8,2)
            pearl_drop((0,-.022,-.098),.134,.031,'ricePearl')
    # 垂袖在肘下形成重力方向的长面。
    for d in (-1,1):
        mats=contrast if d==s else 3
        hanging=[(.723*d,-.206,1.465),(.978*d,-.364,.99),(1.213*d,-.417,.722),(1.256*d,-.493,.169),(1.191*d,-.371,-.111)]
        streamer(hanging,lambda t:.219+.15*sin(t*3.09),mats,'chased',.401,9,7,flair=.063)
def forearm(s,elbow):
    v=V((-s*.617,-.84,.092));side=V((.84,-s*.617,0))
    wrist=elbow+v*.926
    main,contrast,plain,gem=silk_tones(s)
    ps=[elbow+v*a+V((0,0,.028*sin(a*pi))) for a in (-.113,.079,.218,.441,.684)]
    sleeve(ps,[(0,.203),(.173,.268),(.363,.292),(.568,.286),(.711,.244),(.846,.213),(1,.221)],main,side,lambda t:.154*sin(pi*t*.92)**.883+.029,3,False)
    # 内衬露出数道平行绉褶。
    path=curve([elbow+v*a for a in (.557,.667,.775,.866)],7)
    rows=section(path,lambda t:.186-.076*t,lambda t:.194-.086*t,side,'kasaya',28,tab(2,.053,.07,.845,.388),
          flutes=lambda t,a:1+.041*cos(a*7+7*t)+.076*sin(15*t))
    for j in (-7,-5,-1):edge(rows[j],.008,'chased')
    return open_hand(s,wrist,v,side)

