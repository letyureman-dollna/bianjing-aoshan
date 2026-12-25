"""长竿纸糊百戏。八类节目各两种身段，纸胎、销钉、彩纸、吊绳与飘带分层制作。"""
from icon_forms import *
from icon_robes import edge

PROGRAMS=['横笛','击鼓','琵琶','团扇','长袖','弄丸','转盘','纸伞']
ORDER=[6,5,1,7,2,3,4,0,7,1,5,6,0,4,3,2]
INK='kiteInk';RED='kiteRed';SKIN='kiteSkin';LEAF='kiteMetal';SILK='kitePaint';WHITE='kiteTrim'
def carbon(ps,r=.005,n=5,steps=4):
    wick(ps,r,INK,n,steps)
def edging(rows,j,r=.009):
    edge(rows[j],r,LEAF,5)
def rosette_pin(c,r,ma=RED,n=6):
    with at(T(*c)):
        for j in range(n):
            with at(Ry(j*tau/n)):
                ball((0,.004,.548*r),(.246*r,.214*r,.491*r),ma,7,4)
        ball((0,-.016,0),.329*r,LEAF,8,5)
def doll_face(i,style,d,tone):
    skinMat=SKIN;w=.157 if style!=5 else .161
    prof=[(-.189,.016,-.117,-.093),(-.164,.081,-.148,.009),(-.129,.114,-.154,.079),(-.075,.144,-.166,.128),(-.014,w,-.164,.145),(.087,.154,-.147,.15),(.151,.111,-.101,.118),(.206,.004,.015,.032)]
    rows=[]
    for z in np.linspace(-.189,.206,23):
        x,f,b=interp(prof,z)
        rows.append([(x*sin(a*tau/27),mix(f,b,.5-.5*cos(a*tau/27))-.014*exp(-((z+.057)/.031)**2)*max(0,cos(a*tau/27))**54,z) for a in range(27)])
    shell(rows,skinMat)
    # 在额前、颊部和眉骨之间再勾一道淡线，给纸胎留下明暗转折。
    def atFace(x,z,lift=.0025):
        rx,front,back=interp(prof,z)
        return (x,mix(front,back,.5-.5*sqrt(max(.02,1-(x/rx)**2)))-lift,z)
    # 颊色薄涂，眼尾、发际和唇瓣以墨线描出。
    for s in (-1,1):
        def line(points,r=.004,mat=INK):
            wick([atFace(x*s,z,.0037) for x,z in points],r,mat,5,4)
        line([(.016,.023),(.045,.041),(.081,.048),(.115,.037)],.0065)
        line([(.021,-.022),(.043,-.031),(.075,-.033),(.11,-.013)],.0068)
        line([(.026,-.007),(.053,-.019),(.078,-.019),(.107,-.009)],.0023,'burntSienna')
        line([(.029,-.121),(.018,-.131),(0,-.132)],.002,'burntSienna')
        ball(atFace(.077*s,-.089,.004),.0047,WHITE,6,4)
        for k in (0,1):
            line([(.084+.011*k,-.032+.006*k),(.102+.009*k,-.028+.007*k),(.111+.009*k,-.02+.008*k)],.0027)
        for j in range(3):
            x=.099+.009*j
            line([(x,.092-j*.012),(x+.017,.072-j*.012),(x+.028,.033-j*.014)],.003,'hairLine')
        if style not in [2,0,4]:
            with at(T(*atFace(.065*s,-.032,.003))@Rz(.46*s)):ball((0,0,0),(.009,.004,.011),INK,7,4)
        with at(T(*atFace(.094*s,-.073,.0024))@Rz(.691*s)@Rx(.057)):
            ball((0,0,0),(.029,.0041,.014),'rouge',10,5)
        line([(0,-.112),(.016,-.108),(.039,-.11)],.0061,RED)
        line([(0,-.124),(.018,-.121),(.039,-.11)],.007,RED)
        ball((s*.143,-.021,-.035),(.024,.024,.051),SKIN,8,5)
        ring((s*.152,-.04,-.11),.031,.0058,LEAF,'xz',12,4)
        pearl_drop((s*.157,-.043,-.131),.058,.013,WHITE,7)
    ball((0,-.169,-.071),(.019,.017,.022),SKIN,9,5)
    ball((0,-.17,.038),(.008,.006,.017),RED,7,5)
    # 戏妆发髻和花簪。高髻、双鬟、双丸与束发各有轮廓。
    ball((0,.039,.068),(.172,.156,.189),INK,20,10)
    hair=[]
    for v in samples(10):
        row=[]
        for j in range(36):
            a=tau*j/36
            z0=.128*cos(a)-.035*exp(-((abs(sin(a)))/.263)**2)
            z=mix(z0,.227,v)
            rad=.179*sqrt(max(0,1-((z-.037)/.213)**2))
            row.append((rad*sin(a),.004-.982*rad*cos(a),z))
        hair.append(row)
    shell(hair,INK)
    for j in range(0,36,2):
        wick([V(row[j])+V((.003*sin(j*tau/36),-.003*cos(j*tau/36),.002)) for row in hair],.0027,'hairLine',5,1)
    for s in (-1,1):
        path=[(.025*s,-.151,.098),(.103*s,-.146,.139),(.152*s,-.087,.134),(.154*s,.042,.124)]
        strand(curve(path,3),7,.0097,WHITE,cord=LEAF,facets=6,lat=4)
    for e in (-1,1):
        carbon([(e*.095,-.134,.119),(e*.154,-.064,.063),(e*.142,-.077,-.009),(e*.146,-.064,-.034)],.019,6)
        carbon([(e*.124,.064,.129),(e*.173,.059,-.091),(e*.152,.084,-.206),(e*.181,-.009,-.31),(e*.149,-.101,-.424)],.025,6,4)
    h=(style+i//8)%4
    if h in (0,2):
        for e in (-1,1):
            if h==0:
                ring((e*.116,.026,.267),.077,.031,INK,'xz',18,6)
                ring((e*.116,.024,.267),.079,.0068,LEAF,'xz',18,4)
            else:
                ball((e*.156,.033,.18),(.081,.079,.086),INK,12,6)
                ring((e*.151,.031,.188),.078,.008,RED,'xy',15,5)
    else:
        with at(T(0,.036,.244)@Ry(d*.227)):
            lathe((0,0,0),[(-.076,.079),(0,.094),(.039,.084),(.094,.111),(.141,.087),(.162,.027),(.167,.001)],INK,14)
            ring((0,0,.024),.092,.013,LEAF,'xy',16,5)
            rod((-.233,.004,.068),(.24,.004,.094),.008,LEAF,6)
            rosette_pin((d*.208,-.02,.089),.052,RED)
    for e in (-1,1):
        rosette_pin((e*.125,-.11,.124),.061 if e==d else .042,RED if e==d else WHITE)
        if e==d:
            for k in (0,1):
                p=(e*(.175+.024*k),-.077,.101);q=(e*(.181+.036*k),-.084,.013-.054*k)
                rod(p,q,.004,LEAF,5)
                ball(q,.013,WHITE,7,4)
    cabochon((0,-.155,.134),.022,.024,RED,LEAF,8)
def paper_body(tone,d):
    rows=[]
    profile=[(-.956,.239,.167),(-.806,.179,.141),(-.714,.151,.12),(-.58,.164,.139),(-.455,.201,.157),(-.343,.262,.138),(-.289,.211,.116),(-.247,.092,.078)]
    for z in np.linspace(-.956,-.247,17):
        w,r=interp(profile,z)
        rows.append([(w*sin(a*tau/27),-r*cos(a*tau/27),z+.014*sin(a*tau/27+d)) for a in range(27)])
    shell(rows,SILK,repp(tone,2,.124,.879))
    rod((0,0,-.358),(0,0,-.117),.076,SKIN,11,.065)
    for k in (-1,1):
        trim([(k*.087,.022,-.231),(k*.144,-.089,-.317),(k*.099,-.148,-.423),(-k*.124,-.137,-.62+.039*d*k)],.021,WHITE,6,4)
        trim([(k*.111,.018,-.244),(k*.178,-.092,-.325),(k*.131,-.142,-.442),(-k*.101,-.151,-.644+.039*d*k)],.008,LEAF,5,4)
    strand(curve([(-.158,-.088,-.319),(-.109,-.161,-.416),(0,-.18,-.495),(.109,-.161,-.416),(.158,-.088,-.319)],3),12,.011,LEAF,facets=6,lat=4)
    cabochon((0,-.192,-.51),.029,.034,RED,LEAF,n=9)
    lathe((0,-.001,0),[(-.787,.19,.157),(-.71,.169,.141),(-.662,.189,.162)],RED if tone!=1 else INK,24)
    for z,r in [(-.797,.197),(-.673,.191)]:
        tube([(r*sin(a*tau),-.853*r*cos(a*tau),z+.013*sin(a*tau*2+d)) for a in samples(25)],.01,LEAF,5)
    rosette_pin((0,-.167,-.73),.066,WHITE)
    pearl_drop((.002,-.187,-.784),.117,.023,LEAF,8)
def skirt(i,d,tilt,tone,role):
    short=role in (1,5,6,4)
    # 偏心的纸骨折扇，折线随下摆转身偏斜。
    spin=.173*((i%5)-2)
    kick=role in (3,4,5,6,7)
    curveSign=-d if i in (2,6,10,14,15) else d
    def mid(t):return V((curveSign*((.091+.162*(i%3))*t*t+.046*sin(t*5.1)),(.182 if short else .103)*t*t,-.775-(.742 if short and kick else .873 if short else 1.161)*t))
    rows=[]
    for t in samples(21):
        p=mid(t);row=[]
        for a in range(52):
            phi=a*tau/52
            fold=.104*sin(t*3.91+13*phi)+.052*sin(7*phi-2*t)
            w=(.165+.161*t+.154*t*t)*(1+fold)
            y=(.139+.223*t)*(1+fold*.887)
            x=sin(phi+spin*t)
            z=t*t*((.219 if kick else .074)*x*curveSign+.057*cos(5*phi-t*3))+.067*sin(2*t+x)
            row.append(p+V((w*x,-y*cos(phi+spin*t),z)))
        rows.append(row)
    shell(rows,SILK,repp(tone,2,.012,.971),flip=True)
    # 纸胎折面、压金滚边和穗饰。
    t=2 if tone!=2 else 1
    for a in range(0,52,4):
        tube([row[a] for row in rows],.0054,LEAF,4)
    strip=[]
    for row in rows[-4:]:
        p=sum(row,V((0,0,0)))/len(row)
        strip.append([p+(q-p)*1.018 for q in row])
    shell(strip,SILK,repp(t,3,.421,.184),flip=True)
    for b in [0,-1]:edging(strip,b,.0097)
    edge(rows[1],.012,LEAF,5)
    for a in range(0,52,8):
        ball(strip[-1][a],.0176,WHITE,6,4)
    for k in (-1,1):
        # 分出支撑腿和虚腿。膝、踝和鞋尖三处均保留方向。
        top=V((k*.087,0,-.922))
        lift=k==curveSign and kick
        knee=mid(.676)+V((k*(.224 if lift else .134),-.201 if lift else .069,-.029))
        heel=mid(1)+V((k*.117,-.024,-(.496 if short else .149)))
        if lift:
            heel+=V((k*(.317 if short else .276),.168,.356 if short else .217))
        elif not kick:
            heel.x+=k*.117 if i%3 else -.07*k
            heel.z+=.103 if k*curveSign<0 else 0
        kDir=unit(heel-knee)
        ankle=heel-.137*kDir
        leg=curve([top,knee,knee.lerp(ankle,.607)+V((-.039*k,.038,.0)),ankle],5)
        rows=section(leg,lambda t:.091+.037*sin(t*pi)+.021*sin(t*10)-.037*t**6,lambda t:.12-.044*t**4,
            (0,1,0),SILK,13,tab(3 if tone!=3 else 0,.114,.194,.546,.724),flutes=lambda t,a:1+.067*cos(5*a+3*t))
        edging(rows,-3);edging(rows,-1)
        rod(ankle-.052*kDir,heel,.061,WHITE,9,.042)
        for f in (.07,.24):
            v=ankle.lerp(heel,f)
            rod(v,v+kDir*.018,.065,RED,10)
        with at(T(*heel)@Ry(k*(.404 if not lift else 1.084))@Rz((.934 if k==curveSign else .524)*k)@Rx(.217)):
            shoe=curve([(0,.061,.02),(0,.013,-.013),(0,-.116,-.038),(0,-.187,-.009),(0,-.204,.056)],3)
            section(shoe,lambda t:.067*(.11+sin(pi*t**.731)**.44),lambda t:.065*(.092+sin(t*pi)**.59),(1,0,0),INK,10)
            tube([p+V((0,0,.044)) for p in shoe[1:-2]],.012,RED,5)
            tube([p-V((0,0,.039)) for p in shoe[1:-1]],.009,LEAF,4)
            ball(shoe[-1],.019,LEAF,6,4)
    for d0 in (-1,1):
        pts=[(0,-.179,-.719),(.12*d0,-.238,-.916),(.209*d0,-.273,-1.122),(.25*d0+.083*d,-.313,-1.388),(.369*d0+.141*d,-.318,-1.67)]
        streamer(pts,lambda t:.089+.05*t,1 if tone!=1 else 3,LEAF,.513,5,4,True,SILK,.647)


def pinwheel(c,r,tone):
    # 竹圈、双面团扇、六根放射形扇骨。
    with at(T(*c)@Rz(.144)@Ry(-.123)):
        ring((0,0,0),r,.012,LEAF,'xz',32,5)
        rows=[[(r*sin(i*tau/32)*v,.041*(1-v)-.004*cos(6*i*tau/32),r*cos(i*tau/32)*v) for i in range(32)] for v in [.003,.172,.397,.622,.849,1]]
        shell(rows,'kiteFan',projection=lambda p:medallion(tone)(.5+.486*p[0]/r,.5+.486*p[2]/r))
        for j in range(6):
            a=j*tau/6
            rod((0,.049,0),(r*sin(a),.009,r*cos(a)),.005,LEAF,4)
            ball((r*sin(a),.001,r*cos(a)),.014,RED if j%2 else WHITE,7,4)
        ring((0,-.007,0),r*.939,.0042,WHITE,'xz',36,5)
def flute(d):
    a=V((-.138*d,-.202,-.109));b=V((.831*d,-.274,-.18))
    rod(a,b,.023,LEAF,14)
    for q in [.138,.316,.406,.492,.585,.661,.749]:
        ball(a.lerp(b,q)+V((0,-.021,.008)),(.011,.004,.009),INK,9,5)
    for k in [0,.107,.24,.358,.468,.583,.681,.84,.948]:
        p=a.lerp(b,k);q=a.lerp(b,k+.035 if k in (0,.948) else k+.016)
        rod(p,q,.024,RED if k<.18 or k>=.84 else INK,9)
    tassel(a.lerp(b,.879),.203)
    return [a.lerp(b,.237),a.lerp(b,.621)]
def tassel(p,h,m=RED):
    with at(T(*p)):
        rod((0,0,0),(0,0,-h*.36),.0045,LEAF,4)
        ball((0,0,-h*.342),.023,LEAF,7,4)
        for j in range(7):
            x=.027*cos(tau*j/7);y=.024*sin(tau*j/7)
            rod((0,0,-h*.389),(x+.042,y,-h),.009,m,4,.008)
def drum(d):
    center=V((.313*d,-.341,-.499))
    with at(T(*center)@Rz(-.15*d)@Ry(-.16*d)):
        rod((0,.086,0),(0,-.086,0),.239,RED,28)
        for atY in (-.089,.089):
            ring((0,atY,0),.242,.017,LEAF,'xz',27,5)
            rod((0,atY-.003,0),(0,atY+.003,0),.228,WHITE,26)
            for j in range(12):
                a=j*tau/12
                ball((.207*sin(a),atY*1.109,.207*cos(a)),.013,RED,6,4)
        rosette_pin((0,-.104,0),.097,RED,8)
        for k in range(18):
            a=k*tau/18;b=(k+1)*tau/18
            p=V((.244*sin(a),.078*(-1)**k,.244*cos(a)))
            q=V((.244*sin(b),.078*(-1)**(k+1),.244*cos(b)))
            rod(p,q,.006,LEAF,5)
    p=V((-.414*d,-.456,-.165));q=center+V((-.118*d,-.179,.111))
    rod(p,q,.016,LEAF,7)
    ball(q,.061,RED,10,6)
    tassel(center+V((.103*d,0,-.223)),.193)
    return [p,center+V((.19*d,.0,-.098))]
def pipa(d):
    # 琵琶的腹板、弯颈、轸、相品和四根弦。
    m=T(-.127*d,-.271,-.729)@Ry(d*.668)@Rx(.028)
    with at(m):
        lathe((0,0,0),[(-.267,.016,.029),(-.243,.133,.077),(-.158,.219,.101),(-.039,.241,.106),(.089,.203,.096),(.288,.092,.062),(.398,.051,.043),(.496,.034,.035)],'brassShadow',22)
        lathe((0,-.093,0),[(-.246,.022,.002),(-.225,.122,.011),(-.149,.204,.014),(-.047,.232,.024),(.058,.196,.023),(.301,.074,.012),(.384,.038,.004)],LEAF,22)
        rod((0,-.041,.235),(0,-.051,1.012),.044,INK,9,.029)
        trim([(0,-.043,.986),(0,-.041,1.091),(.006,.033,1.134),(.018,.102,1.123)],.034,LEAF,7,4)
        box((0,-.129,-.146),(.246,.036,.036),RED)
        rosette_pin((0,-.117,-.006),.071,RED)
        for s in (-1,1):
            wick([(s*x,-.121,z) for x,z in [(.122,.141),(.132,.112),(.112,.079),(.091,.081),(.087,.09)]],.009,INK,6,4)
            wick([(s*x,-.117,z) for x,z in [(.098,.218),(.168,.096),(.222,-.044),(.173,-.176),(.059,-.229)]],.0054,'brassShadow',6,4)
            for seg in range(4):
                ball((s*(.153+.015*sin(seg*.87)),-.121,.067-.052*seg),.009,RED,8,5)
        for k in range(13):
            z=.169+.048*k
            rod((-.078+.0036*k,-.108,z),(.078-.0036*k,-.108,z),.0052,LEAF,5)
        for k in range(4):
            s=(-1)**k;z=.812+.053*k
            rod((0,-.038,z),(.117*s,-.041,z+.011),.013,LEAF,6,.024)
            rod(((k-1.5)*.032,-.154,-.143),((k-1.5)*.011,-.094,1.043),.0031,WHITE,5)
        tassel((0,.068,1.106),.236)
    return [m@V((-.043*d,-.181,.014)),m@V((.024*d,-.099,.729))]
def fan(d,i):
    p=V((.61*d,-.262,-.083+.148*(i//8)))
    q=p+V((.237*d,.026,.343))
    rod(p-V((.111*d,.0,.157)),q,.012,LEAF,7)
    pinwheel(q,.237,3 if i>=8 else 0)
    tassel(p-V((.111*d,0,.157)),.221)
    return [V((-.763*d,-.118,-.313+.16*(i//8))),p]
def silks(d,i):
    hands=[]
    for k in (-1,1):
        s=d*k
        p=V((.646*s,-.184,-.283+.396*k-.131*(i//8)))
        pts=[p,(.777*s,-.153,p.z+.093),(.853*s,-.061,p.z-.209),(.733*s,-.071,p.z-.565),(.937*s,-.012,p.z-.944),(1.102*s,.114,p.z-.938)]
        streamer(pts,lambda t:.119+.093*sin(t*pi),2 if k>0 else 1,LEAF,.934,6,6,True,SILK,.772)
        hands.append(p)
    return hands
def juggle(d,i):
    p=V((-.576*d,-.265,-.353));q=V((.612*d,-.204,-.121))
    # 细线托住彩球，表现纸偶的瞬间动作。
    arc=curve([p,(-.723*d,-.191,.127),(-.237*d,.036,.449),(.383*d,.029,.402),q],6)
    tube(arc,.0038,'twine',4)
    for n,t in enumerate([.161,.348,.711,.857]):
        b=bylen(arc,t)
        ball(b,.073,[RED,WHITE,RED,LEAF][n],10,7)
        ring(b,.072,.006,LEAF,'xy',10,5)
    return [p,q]
def balance(d,i):
    p=V((.587*d,-.202,-.275));end=p+V((.179*d,0,.791))
    rod(p+V((-.045*d,0,-.21)),end,.014,LEAF,7,.009)
    with at(T(*end)@Ry(.181*d)@Rx(-.169)):
        lathe((0,0,0),[(-.011,.068),(.01,.134),(.023,.174),(.067,.264),(.087,.303),(.101,.313),(.109,.309),(.081,.211),(.062,.046)],RED,24)
        ring((0,0,.098),.312,.015,LEAF,'xy',24,5)
        for k in range(7):ball((.13*sin(k*tau/7),.13*cos(k*tau/7),.113),.052,WHITE,7,4)
    return [V((-.684*d,-.149,-.369)),p]
def parasol(d,i):
    a=V((.295*d,-.131,-.557));q=V((.626*d,.016,.303))
    rod(a.lerp(q,-.139),a.lerp(q,1.104),.016,LEAF,8)
    with at(T(*q)@Ry(d*.36)@Rx(-.262)):
        for j in range(12):
            with at(Rz(j*tau/12)):
                def pos(t,v):
                    angle=tau*v/12
                    return (.537*t*cos(angle),.537*t*sin(angle),-.23*t**1.33-.031*t*sin(v*pi))
                grid([[pos(t,v) for v in samples(5)] for t in samples(5)],SILK,tab(1 if j%2 else 2,.38,.025,.316,.791))
                trim([pos(t,0) for t in samples(6)],.007,LEAF,5,1)
                trim([pos(1,v) for v in samples(6)],.006,LEAF,4,1)
                if j%2:tassel(pos(1,1),.119)
        ball((0,0,.046),.053,RED,9,5)
    return [V((-.593*d,-.181,-.724)),a]
def sleeve_arm(i,k,p,tone,role):
    d=1 if k>0 else -1
    start=V((d*.197,-.016,-.342))
    center=start.lerp(p,.539)+V((d*(.211 if abs(p.x)<.25 else .085),-.029,-.239 if role in (0,1,2) else -.135))
    axis=unit(p-center)
    tip=p-axis*.084
    ps=curve([start,center,tip],7)
    def w(t):return .088+.05*sin(t*pi)+.022*cos(12*t)+.061*t**3
    rows=section(ps,w,lambda t:w(t)*1.11,(0,1,.052),SILK,16,repp(tone,2,.023,.837),
       shift=lambda t:(0,.006,-.076*t*t),flutes=lambda t,a:1+.083*cos(6*a+t*7.894))
    for j in (-4,-1):edging(rows,j)
    sleeve=[[v.lerp(tip,f) for v in rows[-1]] for f in (0,.411,.923)]
    shell(sleeve,INK)
    # 纸臂的压钉与掌心，手指朝握持处收拢。
    for point,r in [(start,.058),(center,.038)]:
        q=point+V((0,-.131,-.021))
        ball(q,r,LEAF,8,4);ball(q+V((0,-.022,0)),r*.633,RED,7,4)
    rod(tip-axis*.041,p,.043,SKIN,8,.039)
    ball(p,(.051,.049,.054),SKIN,10,6)
    up=unit(V((0,1,0)).cross(axis))
    for j in range(4):
        a=p+up*((j-1.5)*.021)
        z=a+axis*(.076-.012*abs(j-1.5))
        if role in (3,4,5) and d*p.x>.612:z+=up*((j-1.5)*.018)
        else:z+=V((0,.022,-.009))
        tube([a-V((0,.022,0)),a+axis*.038-V((0,.033,0)),z],.0109,SKIN,6)
        ball(z,.0106,SKIN,6,4)
    rod(p+up*.038,p+up*.048+.056*axis+V((0,-.026,0)),.016,SKIN,6,.012)


def wind_cloth(i,k,tone,frame):
    # 绸带弯曲使用相互正交的两个行波分量。吊点固定，波幅沿带长递增。
    tag='SleeveWind_'+str(i)
    with batch(tag):
        with at(frame):
            for d in (-1,1):
                outer=d==k
                deck=i%8//2
                length=((1.024,1.008,.881,.731)[deck]+.037*sin(i*1.83)) if outer else (1.07+.063*cos(i*1.943))
                pts=[]
                for t in samples(12):
                    phase=i*1.838+d*1.329
                    x=d*(.137+length*t+.083*sin(3.1*pi*t)*t)-(.183*d*t**4 if outer else 0.)
                    y=.141+.109*t+.106*t*cos(2.3*pi*t+phase)+(.811 if outer else .144)*t**2.27
                    z=-.393+(.126+.207*t)*sin(pi*2.414*t+phase)*t**.644-.522*t**1.21
                    if not outer:z-=.366*t
                    pts.append((x,y,z))
                streamer(pts,lambda t:.082+.068*sin(pi*t*.896),1 if tone!=1 and d==k else 2 if d!=k else 0,LEAF,1.031,6,3,True,SILK,.788)
                if outer:
                    streamer([(x,y+.059,z-.253*sin(a*.226)) for a,(x,y,z) in enumerate(pts)],lambda t:.024+.036*sin(t*pi),3,LEAF,.854,4,3,True,SILK,.638)
    o=core.objects[tag]
    base=o.shape_key_add(name='Fixed')
    for ph,n in [(0.,'Swell'),(pi/2,'Lag')]:
        state=o.shape_key_add(name=n)
        state.slider_min=-1;state.slider_max=1
        for j,p in enumerate(base.data):
            x,y,z=p.co;u=clamp((abs(x)-.236)/.967)
            angle=5.674*u+x*.316+ph
            state.data[j].co=(x+.071*u*cos(angle),y+.157*u*sin(angle-.427),z+.229*u**1.5*sin(angle))
    return tag

def effigy(s,j,k):
    i=int(s>0)*8+j*2+int(k>0)
    role=ORDER[i]
    tone=(1,0,3,1,0,1,1,0,0,0,1,3,1,3,0,1)[i]
    d=k*(1 if i<8 else -1)
    # 分叉提线连到肩后。头部与身体各有朝向。
    tilt=k*(.181+.112*sin(i*1.733)) if role in (5,4,3) else -.13*k+.082*sin(i*1.839)
    frame=T(0,0,-.884)@Ry(tilt)@Rx(.063)@Rz(-s*.091+.117*cos(i*1.734))@S(.968,.819,.973)
    joint=V((0,0,-.217))
    ring((0,0,-.068),.071,.014,LEAF,'xz',17,5)
    rod((0,0,-.027),joint,.0123,'twine',7)
    ball(joint,.036,RED,9,5)
    for sign in (-1,1):
        anchor=frame@V((sign*.173,.039,-.274))
        rod(joint,anchor,.0067,'twine',5)
        ball(anchor,.028,LEAF,7,4)
    with at(frame):
        with at(Rz(-d*(.182 if role!=0 else .051))@Ry(-.126*d+sin(i*.87)*.103)@Rx(.135 if role!=0 else -.019)):
            doll_face(i,role,d,tone)
        paper_body(tone,d)
        skirt(i,k,tilt,tone,role)
        actions=(lambda:flute(d),lambda:drum(d),lambda:pipa(d),lambda:fan(d,i),
          lambda:silks(d,i),lambda:juggle(d,i),lambda:balance(d,i),lambda:parasol(d,i))
        hands=actions[role]()
        for idx,sign in enumerate((-d,d)):
            sleeve_arm(i,sign,hands[idx],tone,role)
    tag=wind_cloth(i,k,tone,frame)
    core.info.setdefault('ribbons',[]).append([tag,webloc((0,0,0)),PROGRAMS[role]])

