"""观灯人、木俑与伎乐人物共享的塑形方法。主角和近旁人物保留独立五指、鬓发和衣褶。"""
from icon_forms import *
from random import uniform as rand
INK='indianInk'
def brow_line(fn,side,points,w,ma):
    ps=curve([(s*side,0,t) for s,t in points],3)
    tube([fn(q.x,q.z,.0018) for q in ps],lambda f:w*(.17+sin(pi*f)**.54),ma,5)
def visage(i,woman=False,kind='street',rich=True):
    skin='face' if woman else 'skin'
    theatrical=kind in ('stage','player','idol')
    if theatrical:skin='whiteClay'
    w=(.122 if woman else .127)+.003*cos(i*2.51)
    ztop=.149
    if not rich:
        ball((0,-.019,-.019),(w,.128,.15),skin,8,5)
        ball((0,.033,.062),(w+.009,.123,.105),'ink',8,5)
        for d in (-1,1):
            rod((.022*d,-.139,-.012),(.082*d,-.117,-.005),.0066,INK,4)
        rod((-.03,-.119,-.086),(.03,-.119,-.086),.0066,'cinnabar',4)
        if woman:
            if i//2%3:
                ball((.01,.053,.171),(.091,.083,.096),'ink',8,4)
            else:
                for d in (-1,1):ball((d*.08,.069,.157),.071,'ink',7,4)
            rod((-.159,.043,.124),(.17,.043,.172),.009,'chased',5)
        elif i%4:
            rod((0,.002,.042),(0,.028,.211),.16,'black',8,.102)
            w=.321 if theatrical else .237
            rod((-w,.081,.15),(w,.081,.15),.019,'black',5)
        else:rod((0,.026,.1),(0,.028,.196),.085,'black',7,.064)
        return
    lift=.016*cos(i*2.648)-.005
    profile=[(-.162,.006,-.069,-.063),(-.148,.052,-.112,-.016),(-.125,.079,-.124,.044),(-.087,.096 if woman else .105,-.129,.088),
      (-.046,w*.962,-.134,.108),(-.009,w,-.137,.111),(.038,w*1.01,-.139,.116),(.069,.119,-.127,.109),
      (.104,.096,-.091,.081),(.131,.052,-.041,.059),(.149,.003,.016,.022)]
    def delta(x,z):
        x=abs(x)
        def g(a,b,c,d):return exp(-((x-a)/c)**2-((z-b)/d)**2)
        return .0084*g(.061,-.053,.033,.029)+.006*g(.044,.007,.059,.018)-.008*g(.053,-.017,.035,.014)+.017*g(0,-.029,.014,.032)+.021*g(0,-.052,.019,.012)+.009*g(.018,-.058,.012,.013)+.008*g(0,-.088,.032,.015)+.007*g(0,-.124,.036,.023)
    def facet(x,z,off=0):
        r,f,b=interp(profile,z)
        k=sqrt(max(0.,1-(x/r)**2))
        return V((x,mix(f,b,.5-.5*k)-delta(x,z)*min(1,2*k)-off,z))
    rings=[]
    for z in np.linspace(-.162,ztop,31 if theatrical else 23):
        r,f,b=interp(profile,z);row=[]
        for a in range(40 if theatrical else 32):
            p=tau*a/(40 if theatrical else 32)
            k=cos(p);x=r*sin(p)
            row.append((x,mix(f,b,.5-.5*k)-delta(x,z)*clamp(2*k),z))
        rings.append(row)
    shell(rings,skin)
    dark='sable' if woman else 'indianInk'
    for d in (-1,1):
        curveBrow=[(.016,.01),(.037,.023),(.064,.029+lift*.213),(.096,.019)]
        brow_line(facet,d,curveBrow,.0047 if woman else .0063,dark)
        blink=i%5==4 and theatrical
        angle=.004 if woman else -.001
        pupils=.052+.004*cos(i*1.69)
        if not blink:
            whites=[];r=.029
            for l in (-1.,-.4,.3,1.):
                row=[]
                for t in samples(10):
                    a=2*t-1;z=-.017+angle*a+.0088*(1-a*a)*l
                    row.append(facet(d*(pupils+a*r),z,.0023))
                whites.append(row)
            grid(whites,'sclera',flip=d<0)
            p=facet(d*pupils+.0017*sin(i),-.017,.0034)
            with at(T(*p)@Rz(.419*d)):
                ball((0,0,0),(.0084,.0039,.0075),'pupil',10,5)
                ball((-.0021,-.0037,.003),.0017,'ricePearl',6,4)
        brow_line(facet,d,[(.021,-.018),(.046,-.009 if not blink else -.024),(.073,-.012 if not blink else -.02),(.092,-.013+angle)],.0038,INK)
        brow_line(facet,d,[(.024,-.021),(.053,-.026),(.081,-.017+angle)],.00175,'burntSienna')
        brow_line(facet,d,[(.029,-.004),(.052,.0005),(.081,-.006)],.0016,'burntSienna')
        brow_line(facet,d,[(.005,-.061),(.012,-.064),(.02,-.061)],.0024,'burntSienna')
        brow_line(facet,d,[(0,-.089),(.009,-.086),(.016,-.089),(.031,-.086)],.0042,'cinnabar' if woman else 'burntSienna')
        brow_line(facet,d,[(0,-.095),(.015,-.094),(.029,-.087)],.0044,'rouge' if woman else 'burntSienna')
        if theatrical or woman:
            with at(T(*facet(d*.079,-.057,.0007))@Rz(d*.676)@Rx(.143)):
                ball((0,0,0),(.016,.0028,.0068),'rouge' if theatrical else 'warmClay',11,5)
        with at(T(d*w,-.007,-.037)@Rz(.641*d)):
            ball((0,0,0),(.018,.022,.039),skin,10,6)
            wick([(d*.005,-.018,-.018),(d*.009,-.019,.017),(-d*.006,-.019,.027),(-d*.009,-.018,.007),(0,-.022,0)],.0034,'warmClay',5,3)
            if woman:
                ring((0,-.012,-.044),.016,.0038,'chased','xz',12,5)
                ball((0,-.012,-.061),(.007,.007,.013),'ricePearl',7,4)
        if not woman and i%3!=0:
            for k in range(3):
                pts=[(.005,-.074-k*.002),(.022,-.079-k*.003),(.033,-.086-k*.003),(.045,-.094-k*.006)]
                brow_line(facet,d,pts,.0021,'sable')
    if theatrical and woman:
        p=facet(0,.025,.002)
        ball(p,(.0037,.003,.009),'cinnabar',9,6)
    # 在额头留出发际，梳理出的发束沿后脑收至髻根。
    cap=[]
    for v in samples(9):
        row=[]
        for j in range(36):
            a=tau*j/36;ct=cos(a)
            cut=.089*ct-.011-.011*max(0,ct)**48
            z=mix(cut,.171,v)
            rad=sqrt(max(.002,1-((z-.018)/.155)**2))
            row.append(V(((w+.013)*sin(a)*rad,-(.141+.012*ct)*ct*rad+.002,z)))
        cap.append(row)
    shell(cap,dark)
    for j in range(0,36,2):
        phi=tau*j/36
        path=[q[j]+V((.002*sin(phi),-.002*cos(phi),.0016)) for q in cap[:-1]]
        tube(path,lambda f:.0023*(.18+sin(f*pi)**.49),'hairLine',4)
    for d in (-1,1):
        wick([(d*.086,-.096,.093),(d*.119,-.054,.042),(d*(w-.004),-.049,-.004),(d*.117,-.054,-.047)],.014,INK,7,4)
    if not woman and i%4==2:
        for d in (-2,-1,0,1,2):
            path=[(.012*d,-.115,-.115),(.0145*d,-.103,-.148),(.013*d,-.101,-.182),(.016*d+.009,-.093,-.226+.007*abs(d))]
            tube(curve(path,4),lambda t:(1.-t*.951)*.011,'sable' if d%2==0 else 'hairLine',6)
def adorn(i,woman=False,kind='street',rich=True):
    if not rich:return
    festive=kind!='street'
    accent=['coral','kingfisher','lapis','ricePearl'][i%4]
    if woman:
        style=(i//2)%3
        if style==0:
            for d in (-1,1):
                with at(T(.079*d,.054,.139)@Ry(.324*d)):
                    ball((0,0,0),(.073,.078,.091),'indianInk',12,9)
                    for size in (.064,.076):
                        ring((0,0,.001),size,.0037,'hairLine','yz',15,5)
                    ring((0,0,-.038),.067,.0084,'silk','xy',19,5)
        elif style==1:
            lathe((0,.043,0),[(.092,.069),(.137,.094),(.161,.078),(.211,.09),(.237,.081),(.263,.033),(.268,.003)],'indianInk',17)
            for z in (.157,.178):
                ring((0,.043,z),.081,.0058,'chased','xy',21,5)
        else:
            with at(T(.016,.036,.152)@Ry(.297)):
                for h in range(-1,2):
                    ring((0,.023*h,.013),.077,.025,INK,'xz',18,8)
                ring((0,-.047,.013),.078,.0042,'chased','xz',18,5)
            ball((0,.119,.073),(.093,.063,.091),INK,13,8)
        rod((-.167,.046,.129),(.179,.042,.167),.0058,'chased',7,.009)
        for d in (-1,1):
            spot=(.125*d,-.049,.098+.021*d)
            with at(T(*spot)@Rz(.679*d)@Ry(-.279*d)):
                for k in range(5):
                    with at(Ry(tau*k/5)):
                        ball((0,-.004,.024),(.011,.009,.019),accent if k%2 or festive else 'ricePearl',7,4)
                ball((0,-.017,0),.0116,'chased',7,4)
                if d<0 or festive:pearl_drop((0,-.006,-.019),.076,.011,accent,8)
    elif kind=='official' or i%4:
        profile=[(.039,.132,.145),(.086,.146,.161),(.159,.143,.146),(.206,.114,.101),(.217,.065,.05),(.219,.009,.009)]
        lathe((0,.005,0),profile,'indigo' if festive else 'ink',19)
        for h,r in ((.061,.149),(.153,.148)):
            tube([(r*.975*sin(a*tau),-r*1.056*cos(a*tau),h-.011*cos(tau*a)) for a in samples(23)],.0063,'black' if not festive else 'chased',6)
        if festive:cabochon((0,-.164,.104),.027,.037,accent,'chased',11)
        for d in (-1,1):
            w=.321 if festive else .233
            ps=curve([(.107*d,.042,.129),(.196*d,.069,.138),(w*d,.084,.161),(d*(w+.034),.09,.174)],3)
            section(ps,lambda t:.014+.011*sin(t*pi),lambda t:.007+.004*sin(pi*t),(0,0,1),'indianInk',9)
            if festive:wick([p+V((0,-.009,.007)) for p in ps],.002,'chased',4,1)
    else:
        with at(T(.003,.044,.157)@Ry(.106)):
            lathe((0,0,0),[(-.057,.063),(.008,.084),(.048,.072),(.068,.006)],'indianInk',15)
            rod((-.105,0,.005),(.119,0,.018),.007,'bamboo',7)
            ring((0,0,-.023),.074,.007,'indigo','xy',14,5)
    if kind=='stage':
        for d in (-1,1):
            path=curve([(.053*d,-.084,.117),(.089*d,-.003,.214),(.111*d,.064,.302)],4)
            tube(path,.007,'chased',6)
            pearl_drop(path[-1],.083,.017,'coral' if i%2==0 else 'kingfisher',9)
            ball(path[-1],.032,'ricePearl',9,6)
def face(i,woman,kind='street',rich=True):
    visage(i,woman,kind,rich);adorn(i,woman,kind,rich)

def grip(center,tangent,scale=1.,hold=(0,0,1),side=1,mat='whiteClay',open_palm=False,rich=True):
    # 方向由掌心和腕部定义，握物时四指绕物件横轴弯曲。
    p=V(center);axis=unit(tangent);s=side
    up=V(hold)
    if up.length<.01:up=V((0,0,1))
    cross=up.cross(axis)
    if cross.length<.17:cross=axis.orthogonal()
    normal=cross.normalized()
    if normal.y>0:normal=-normal
    up=axis.cross(normal).normalized()
    if up.dot(V(hold))<0:up=-up
    def atPoint(x,y,z):return p+scale*(axis*x+up*y+normal*z)
    if not rich:
        rod(p-.106*scale*axis,p,.032*scale,mat,5,.043*scale)
        ball(p,(.047*scale,.056*scale,.048*scale),mat,7,4)
        return
    # 掌根逐渐扩至掌指关节。
    points=[atPoint(x,0,z) for x,z in [(-.091,0),(-.062,-.002),(-.039,-.009),(-.012,-.023),(.008,-.029),(.024,-.021)]]
    width=(.033,.031,.041,.048,.045,.025)
    section(points,lambda t:scale*width[round(t*5)],lambda t:scale*(.031-.011*t),up,mat,12)
    for j in range(4):
        y=(1.5-j)*.021*s
        size=(.956,1.033,.989,.824)[j]
        r=(.0107,.0115,.0108,.00955)[j]
        if open_palm:
            path=[atPoint(x*size,y*m,z) for x,m,z in [(-.009,1,-.026),(.033,1.25,-.024),(.067,1.413,-.016),(.088,1.516,-.014)]]
        else:
            path=[atPoint(x*size,y*m,z) for x,m,z in [(-.011,1,-.024),(.017,1.047,-.023),(.033,1.062,-.008),(.032,1.066,.019),(.004,1.091,.031)]]
        trail=curve(path,3)
        tube(trail,lambda t:scale*r*(1.047+.073*cos(t*tau*2)-.24*t**4),mat,8)
        tip=path[-1]
        ball(tip,scale*r*.838,mat,8,5)
        v=unit(trail[-1]-trail[-3])
        edge=unit(up.cross(v))
        if edge.dot(normal)<0:edge=-edge
        tube([tip-.013*scale*v+.0086*scale*edge,tip-.002*scale*v+.007*scale*edge],.0046*scale,'nail',6)
    thumb=([(-.06,.019,-.006),(-.039,.042,.003),(-.012,.059,.019),(.012,.064,.018)] if open_palm else [(-.066,.017,-.007),(-.042,.034,.007),(-.019,.032,.029),(.009,.023,.038)])
    trail=curve([atPoint(x,y*s,z) for x,y,z in thumb],4)
    tube(trail,lambda t:(.021-.009*t)*scale,mat,9)
    ball(trail[-1],.012*scale,mat,8,4)
def sleeved(a,b,c,w,mat,edge='chased',rich=True,accent=3,flare=.36,pattern=True):
    start,elbow,tip=map(V,(a,b,c))
    axis=unit(tip-elbow)
    curvePoints=[start,start.lerp(elbow,.49)+V((0,0,.17*w)),elbow,elbow.lerp(tip,.53),tip]
    path=curve(curvePoints,5 if rich else 2)
    if not rich:
        tube(path,lambda t:w*(.974+.126*sin(t*pi)+flare*t**3),mat,6)
        rod(tip-axis*.052,tip,w*(1+flare),edge,7)
        return
    def radius(t):return w*(.894+.278*sin(pi*t)+flare*t**3+.075*sin(4.671*pi*t))
    ref=unit((elbow-start).cross(tip-elbow))
    if ref.length<.8:ref=axis.orthogonal()
    shape=section(path,radius,lambda t:radius(t)*(1.011+.168*t),ref,mat,18,repp(accent,2,.099,.791),
        shift=lambda t:(0,-.037*w*sin(t*pi),-w*(.263*sin(t*pi)**2+flare*.548*t*t)),
        flutes=lambda t,p:1.+.051*sin(7*p+t*3.55)+.049*cos(4*p-t*9.6)+.048*sin(3*p+.37*cos(t*29)))
    welt=[]
    for row in shape[-5:]:
        center=sum(row,V((0,0,0)))/len(row)
        welt.append([center+(p-center)*1.031 for p in row])
    shell(welt,'kasaya' if pattern else edge,repp(accent,2,.283,.236))
    for t in [0,3,4]:tube(welt[t]+[welt[t][0]],.006 if t else .007,edge if t!=3 else 'chased',5)
    opening=[[v.lerp(tip,f)-axis*.019*f for v in welt[-1]] for f in (0,.461,.834,1)]
    shell(opening,'brassShadow' if pattern else 'ink')
    return tip
def coat(i,ma,belt,border,woman,rich=True,kind='street',start=None):
    bottom=(.115 if woman else .224) if start is None else start
    formal=kind!='street'
    panel=i%4
    tail=.061*sin(1.819*i)
    width=.311 if woman else .278
    count=32 if rich else 10
    levels=[(bottom,width,.213),(bottom+.067,width-.016,.209),(.46,.272,.19),(.691,.242,.175),(.854,.205,.151),(.99,.177,.132),
      (1.028,.176,.133),(1.108,.188,.146),(1.242,.207,.15),(1.335,.218,.135),(1.381,.189,.111),(1.436,.074,.074)]
    def pt(h,phi,extra=0):
        x,y=interp(levels,h)
        f=clamp((.978-h)/(.978-bottom))
        crease=.084*sin(11*phi+1.324*f+i+.38*sin(f*11.3))+.036*cos(16*phi+.517*i+.22*f)
        upper=.043*sin(phi*6+h*7+.96*i)+.043*sin(8*phi-16*h)
        s=1+(crease*(.27+.73*f) if h<1.01 else upper)
        return V(((s*x+extra)*sin(phi)+f*f*tail*.394,-(s*y+extra)*cos(phi)+f*.028*sin(i*1.118),h+f**2*.012*sin(phi*7+i)))
    def row(h,extra=0):return [pt(h,tau*k/count,extra) for k in range(count)]
    hs=sorted([v[0] for v in levels]+([.38,.534,.585,.799,.893,1.042,1.174,1.286] if rich else []))
    if not rich:hs=[bottom,.481,.867,.994,1.142,1.324,1.436]
    shell([row(h) for h in hs],ma,repp(panel if ma!='pattern' else 3,3,.017,.956))
    hem='kasaya' if formal and rich else border
    shell([row(bottom+v,.004) for v in [.001,.034 if not formal else .078]],hem,repp((panel+1)%4,4,.091,.19))
    shell([row(k,.006) for k in [.943,.992,1.024]],belt,repp(panel,3,.266,.33))
    # 右衽交领，沿胸前的织物曲面逐段裁出襟缘，里层收于翻领之下。
    for d in (-1,1):
        pts=[(1.433,2.124),(1.417,1.245),(1.374,.756),(1.302,.434),(1.189,.006)]
        if d>0:pts.extend([(1.092,-.493),(.995,-1.267)])
        path=curve([(v*d,0,h) for h,v in pts],4 if rich else 1)
        def collar(p,side=0,rise=0):
            q=pt(p.z+side*.011*.5*(1+cos(p.x)),p.x+side*d*.068,.008+rise)
            q.y-=.008 if d==1 else .001
            return q
        ma0='ivory' if ma!='linen' else 'oldgold'
        if rich:
            ribbon=[[collar(p,t,.006*(1-t*t)) for t in (-1,-.5,0,.5,1)] for p in path]
            grid(ribbon,ma0,flip=d>0)
            for t in (-1,1):
                tube([collar(p,t,.002) for p in path],.0047,'chased' if formal else belt,5)
            if formal:tube([collar(p,.47,.0048) for p in path],.0022,'chased',4)
        else:tube([collar(p) for p in path],.018,ma0,4)
    if not rich:return
    for h in [bottom+.006,bottom+(.079 if formal else .037),.943,1.022]:
        pts=row(h,.007);tube(pts+[pts[0]],.006,'chased' if formal else border,5)
    band=3 if ma=='kasaya' else panel
    if formal or i%3==1:
        # 两列锦襕与斜纹缘边。
        for d in (-1,1):
            rows=[]
            for t in samples(18):
                h=mix(bottom+.079,.94,t)
                phi=d*(.637-.338*t+.052*sin(t*pi*2.56+.169*i))
                rows.append([pt(h,phi+.086*(u*2-1),.009) for u in samples(4)])
            grid(rows,'kasaya',tab(band,.33,.011,.123,.916))
            for j in [0,-1]:tube([q[j] for q in rows],.0046,'chased' if formal else belt,4)
    tube([pt(mix(bottom+.052,.941,t),-.28+.159*cos(2*t+i),.008) for t in samples(12)],.006,border,5)
    if not formal:
        rows=[row(h,.003) for h in (bottom+.044,bottom+.092)]
        shell(rows,'kasaya',repp(panel,4,.36,.091))
    cabochon((0,-.142,.982),.031,.024,'coral' if i%2 else 'kingfisher','chased',9)
    if formal:
        for d in (-1,1):
            trail=[pt(mix(.951,bottom+.129,t),d*(.081+.09*t+.039*sin(t*8.08)),.019) for t in samples(18)]
            sash(trail,.042,belt,normal=(0,1,0),edge='chased')
            pearl_drop(trail[-1],.058,.011,'ricePearl',7)
        ps=curve([(-.178,-.108,1.354),(-.134,-.149,1.281),(0,-.181,1.191),(.134,-.149,1.281),(.178,-.108,1.354)],3)
        strand(ps,11,.012,'ricePearl','chased',7,4)
        cabochon((0,-.181,1.173),.026,.036,'coral','chased',10)
def shoe(x,y,rich=True):
    if not rich:
        ball((x,y-.059,.078),(.074,.142,.061),'black',7,4)
        return
    with at(T(x,y,0)):
        def outline(t,v):
            a=t*tau;w=sin(a)
            front=max(0,cos(a))
            width=.073*(1+.067*front)
            return V((w*width*(.91+.085*sin(v*pi)), -.051-.14*cos(a)+.028*v*front,.012+v*(.098+.028*cos(a)**2)+front**6*(.023+.046*v**3)))
        shell([[outline(a/18,t) for a in range(18)] for t in samples(5)],'ink')
        for v in (.13,.811):
            tube([outline(t,v) for t in samples(18)],.0063,'oldgold' if v>.43 else 'charcoal',5)
        ball((0,-.045,.089),(.068,.119,.048),'ink',12,6)
        wick([(0,-.128,.119),(0,-.147,.154),(0,-.158,.188),(0,-.169,.153)],.015,'brassShadow',6,3)
def street(i,rich=True,stage=False):
    woman=bool(i%2)
    color=['carmine','peach','bottle','robes','indigo','silk','moss','turquoise','linen','plum','teal','claret'][i%12]
    lining='teal' if i%3==0 else 'vermilion'
    border='oldgold' if i%4==0 else 'linen'
    if stage:
        color='kasaya' if i in [1,3,4] else 'pattern' if i in [0,5] else 'jin'
        border='chased';lining='teal' if i%2==0 else 'silk'
    kind='stage' if stage else 'street'
    for d in (-1,1):
        x=.113*d;y=rand(-.09,.08)
        shoe(x,y,rich)
        rod((x,y,.095),(.09*d,0,.79),.058,'charcoal',8 if rich else 5,.106)
    coat(i,color,lining,border,woman,rich,kind,.1 if stage else None)
    if stage:
        for d in (-1,1):
            # 肩轴外做分瓣铜覆片，内圈随动处留缝。圆销露在衣缘外。
            with at(T(.196*d,.002,1.32)@Ry(d*.179)):
                ball((0,0,0),(.105,.112,.108),'brassShadow',20,12)
                for k in range(9):
                    with at(Rz(tau*k/9)):
                        def scale_piece(u,t):
                            a=(u-.5)*.723
                            v=.114+t*1.624+.243*sin(pi*u)*t**3
                            r=.119+.007*sin(pi*u)
                            return (r*sin(v)*sin(a),-r*sin(v)*cos(a),r*cos(v))
                        scales=[[scale_piece(u,t) for u in samples(5)] for t in samples(6)]
                        grid(scales,'chased' if k%2 else 'leaf',flip=True)
                        tube(scales[-1],.004,'chased',5)
                        tube([row[2] for row in scales],.0028,'brassShadow',5)
                cabochon((0,-.124,-.006),.038,.038,'kingfisher' if i%2 else 'coral','chased',13)
                ring((0,-.125,-.006),.047,.005,'oldgold','xz',17,5)
    else:
        for d in (-1,1):
            up=i%3==0 and d>0
            start=(.172*d,0,1.32)
            bend=V((.245*d,-.03,1.118))
            p=V((.321*d,-.318,1.189)) if up else V((.061*d,-.305,1.075))
            if i%5==1 and not up:p=V((.217*d,-.191 if d==1 else -.195,1.005))
            axis=unit(p-bend)
            wrist=p-axis*.087
            sleeved(start,bend,wrist,.093,color,border,rich,i%4,.245,i%2==1)
            rod(wrist-axis*.012,wrist+axis*.036,.033,'face',9 if rich else 5)
            staff=(-.53,-.241,.71) if d<0 and i==1 else (.48-p.x,-.47-p.y,1.60-p.z)
            grip(p,axis,1.,staff,d,'face',d<0 and i%3==0,rich)
    rod((0,0,1.383),(0,0,1.529),.071,'skin',12 if rich else 6)
    turn=rand(-.28,.28)
    with at(T(0,-.009,1.57)@Rz(turn)@Rx(-.017-.066*sin(i*2.26))):
        face(i,woman,kind,rich)
