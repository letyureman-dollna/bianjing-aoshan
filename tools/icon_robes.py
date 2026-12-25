"""莲座与衣纹。膝部以同一衣面连接，前襟跨过膝头逐渐垂直，在莲台外形成堆褶。"""
from icon_forms import *

def silk_tones(s):
    return (0,1,'teal','kingfisher') if s<0 else (1,0,'silk','coral')
def edge(row,r=.012,m='chased',k=6,loop=True):
    tube([*row,row[0]] if loop else row,r,m,k)
def lotus_seat(s):
    # 束腰上下两层莲瓣。各瓣的脊线与叶缘为独立起伏。
    lathe((0,0,0),[(-.647,.437),(-.618,.826),(-.567,.982),(-.52,.949),(-.467,.946),(-.414,1.108),(-.212,1.198),(-.087,1.136),(.007,1.045),(.054,.917),(.066,.001)],'brassShadow',56)
    for h,r,b,m in [(-.572,.98,.039,'chased'),(-.508,.958,.017,'leaf'),(-.473,.956,.016,'chased'),(-.433,1.121,.025,'chased'),(-.191,1.138,.026,'chased'),(-.156,1.134,.013,'leaf'),(.024,1.113,.028,'chased')]:
        ring((0,0,h),r,b,m,'xy',64,7)
    for j in range(24):
        with at(Rz(tau*j/24)):
            for band in (0,1):
                with at(Rz(pi*band/24)@T(0,-1.147,-.228 if band==0 else -.169)@Rx(-.854 if band==0 else -.617)):
                    rows=petal(.174 if band==1 else .188,.405 if band==0 else .369,.103,
                      'chased' if not band else 'celadon' if s==1 else 'brassShadow','leaf',sides=8,steps=10)
                    for q in (0,-1):tube([row[q] for row in rows],.009,'chased',5)
                    if band==1:
                        with at(T(0,-.023,.018)):
                            petal(.103,.277,.089,'leaf' if s<0 else 'chased','brassShadow',sides=6,steps=7)
            with at(T(0,-1.085,-.418)@Rx(-.466)):
                petal(.135,.264,.143,'chased','leaf',sides=6,steps=7)
            cabochon((0,-1.164,-.348),.057,.056,'kingfisher' if j%2 else 'coral',n=8)
            pearl_drop((0,-1.194,-.389),.137,.037,'ricePearl',8)
    # 金座上的低矮坐垫。
    lathe((0,0,0),[(-.027,1.018),(.033,1.098),(.068,1.107),(.121,.976),(.161,.66),(.17,.018)],'claret',52)
    ring((0,0,.064),1.102,.017,'leaf','xy',56,6)
def lap(s):
    main,contrast,plain,gem=silk_tones(s)
    # 从坐垫上沿翻过两膝，向腰下回收。波峰沿斜向跨越膝面。
    prof=[(0,.47,.112,.419),(.057,.801,.101,.696),(.137,1.017,.132,.845),(.196,1.126,.194,.958),
      (.30,1.198,.286,1.021),(.398,1.191,.381,1.026),(.482,1.152,.47,.982),(.577,1.053,.55,.919),
      (.674,.912,.591,.822),(.792,.723,.582,.645),(.935,.6,.542,.54),(1,.44,.484,.398)]
    def row(u,v,extra=0):
        a=tau*(u-.5)
        x,z,y=interp(prof,v)
        cu,su=cos(a),sin(a)
        knee=sin(2.16*a)**2*clamp((cu+.57)*1.316)
        drape=sin(pi*v)**.83*(.017*sin(19*a+7.6*v)+.012*cos(9*a-6.36*v)+.006*cos(31*a-8*v))
        flow=cos(12.6*pi*v+.87*cos(a*6)+2.82*su+.6*sin(7*v+su*4))
        ripple=(.021*flow+.011*sin(18*pi*v+2.02*sin(4*a)))*sin(pi*v)**.85
        us=x+extra+ripple+drape
        vs=y+extra+drape+ripple
        xx=us*su*(1+.091*cu**2)
        yy=-vs*cu*(1+.154*su**2)-.043+.017*s*su
        zz=z+(.128*knee+.044*sin(3*a+v*4)+.014*su*s)*sin(pi*v)+.621*ripple+.016*drape
        return V((xx,yy,zz))
    shell([[row(i/123,v) for i in range(123)] for v in samples(52)],'kasaya',repp(main,4,.043,.747))
    # 搭覆膝前的斜褶。上端向鬓侧展开，下缘按腿部切线归到裙面。
    for d in (-1,1):
        for k in range(2):
            rows=[]
            for t in samples(33):
                v=.202+.151*k+.219*t+.054*sin(t*pi)+.028*s*d
                u=.5+d*(.022+.347*t+.014*k)
                lift=.018+.038*sin(pi*t)
                w=.076+.053*sin(t*pi)
                rows.append([row(u,v+w*p,lift+.015*sin(p*pi)) for p in samples(6)])
            grid(rows,('kasaya' if k==0 else plain),lambda u,v:tab(3,.061,.124,.127,.816)(u,v),flip=d==1)
            edge([q[0] for q in rows],.012,'chased',6,False)
            if not k:edge([q[-1] for q in rows],.009,'leaf',5,False)
    # 腰前垂髻形裙片，膝上贴身，膝下用加深的褶皱承接莲座。
    profile=[(0,.188,-.432,.858,.009),(.116,.301,-.502,.722,.024),(.287,.361,-.699,.627,.042),
        (.438,.439,-.962,.546,.053),(.533,.491,-1.141,.43,.066),(.68,.558,-1.237,.172,.092),
        (.809,.627,-1.359,-.024,.097),(1,.66,-1.393,-.363,.098)]
    def flap(u,v,d=0):
        t=2*u-1;w,y,z,h=interp(profile,v)
        ang=t*(4.83*pi+.488*v)+.335*sin(4.71*v)
        a=h*(.871*cos(ang)+.247*sin(ang*2+.4))
        x=w*t+.067*s*sin(v*3.263)+.034*s*(1-v)
        y+=.197*t*t*v-.048*sin(v*pi)-a*(.309+v*.707)-d
        z+=.156*t*t*v**.861+a*.861*(.24+sin(pi*v))+.03*v*v*sin(ang*.75)+d*(1-v)
        return V((x,y,z))
    grid([[flap(u,v) for u in samples(76)] for v in samples(49)],'kasaya',tab(3),flip=True)
    for j in (0,1):
        edge([flap(j,v,.008) for v in samples(56)],.013,'chased',5,False)
    for t in (.928,.963,1.):
        edge([flap(u,t,.01) for u in samples(81)],.012 if t!=.963 else .006,'chased' if t!=.963 else 'ricePearl',6,False)
    # 披帛贴合裙面，两端对绕后顺着外侧褶纹下垂。末端往外挑起，露出里衬。
    for d in (-1,1):
        rows=[]
        for v in samples(64):
            f=clamp(v*1.87)
            c=d*mix(-.271,.651,f*f*(3-2*f))+.023*sin(v*7.19)
            w=.071+.024*cos(v*pi*2.17)
            row=[]
            for u in samples(8):
                a=.5+.5*c+(u-.5)*w*2
                q=flap(a,v,.042+.012*s*d+.017*sin(u*pi))
                q.z-=.121*v**8
                q.y-=.053*sin(v**6*pi)
                row.append(q)
            rows.append(row)
        grid(rows,'kasaya',lambda u,v:medallion(contrast)(.008+u*.222,.02+.97*v),flip=True)
        for j in [0,-1]:edge([row[j] for row in rows],.009,'chased',5,False)
        for k in (-3,-1):edge(rows[k],.011 if k==-1 else .006,'leaf',5,False)
        for j in (1,4,7):
            pearl_drop(rows[-1][j],.087 if j==4 else .054,.0152,gem if j==4 else 'ricePearl',8)
def body(s):
    main,contrast,plain,gem=silk_tones(s)
    # 脖颈、锁骨和交领深处的三道起伏。
    prof=[(1.289,.396,.285,.018),(1.532,.503,.353,0),(1.628,.544,.349,.007),(1.711,.521,.303,.015),(1.791,.357,.255,.026),(1.865,.229,.203,.028),(1.935,.206,.197,.03),(2.064,.209,.213,.031),(2.219,.286,.27,.016)]
    def collar(t):
        w,d,offset=interp(prof,t)
        row=[]
        for a in range(64):
            u=tau*a/64
            r=d+.009*sin(88*t)*(exp(-((t-1.92)/.114)**2))
            y=offset-r*cos(u)+.008*exp(-((t-1.752+.111*abs(sin(u)))/.029)**2)
            row.append((w*sin(u),y,t))
        return row
    shell([collar(t) for t in np.linspace(1.289,2.217,48)],'whiteClay')
    prof=[(.325,.702,.568),(.483,.75,.584),(.638,.614,.526),(.86,.481,.418),(1.051,.436,.39),(1.211,.449,.368),(1.468,.493,.38),(1.609,.564,.36),(1.693,.587,.336),(1.776,.446,.27)]
    def cloth(t,a,offset=0):
        w,d=interp(prof,t)
        crest=.012*cos(13*a+3.83*t)+.009*sin(26*a-1.75*t)+.011*sin(39*t+2.6*cos(3*a))
        lift=.338*max(0,cos(a))**4*clamp((t-.675)/1.093)**3
        return V(((w+crest+offset)*sin(a),-(d+crest+offset+.061*lift)*cos(a)-.015,t-lift))
    shell([[cloth(t,tau*i/84) for i in range(84)] for t in np.linspace(.325,1.776,51)],plain)
    # 裹胸与斜襟，交领处的金边随衣面转折。
    for d in (-1,1):
        def panel(t,u):
            a=d*mix(-.84+1.282*t,.869+1.033*t,u)
            q=cloth(.732+1.017*t,a,.028+.018*(1-d*s)+.027*sin(pi*u)+.019*sin(8.301*u+.533*t))
            q.z+=.021*cos(5.34*u+3.76*t)*sin(pi*t)
            return q
        rows=[[panel(t,u) for u in samples(32)] for t in samples(32)]
        grid(rows,'kasaya',tab(main,.009,.058,.881,.884),flip=d<0)
        for j in (0,1):
            edge([r[j] for r in rows],.011 if not j else .006,'chased',5,False)
        edge(rows[-1],.011,'chased',5,False)
        # 里领和从肩上垂下的对色披帛。
        pts=[(d*.236,.163,1.844),(d*.323,-.104,1.782),(d*.296,-.337,1.583),(d*.165,-.448,1.359),(-d*.064,-.503,1.126),(-d*.361,-.401,.884)]
        streamer([(x,y+.013*d*s,z) for x,y,z in pts],lambda t:.132-.035*t,2,twist=.147,n=8,steps=7)
        pts=[(d*.334,.194,1.759),(d*.524,.013,1.758),(d*.487,-.341,1.537),(d*.398,-.451,1.232),(d*.258,-.517,1.001),(d*.208,-.53,.854)]
        streamer(pts,lambda t:.201-.045*t,contrast,twist=.212,steps=7,n=10)
        rosette((d*.476,-.319,1.619),.102,gem,'chased',7)
    lathe((0,0,0),[(.785,.557,.476),(.841,.557,.499),(.929,.541,.492),(.953,.513,.47)],'kasaya',40,repp(3,3,.04,.179))
    for z,wd,ht in [(.811,.56,.504),(.848,.563,.51),(.901,.556,.51),(.94,.548,.508)]:
        edge([(wd*sin(t*tau),-ht*cos(t*tau),z+.023*cos(t*tau*3)) for t in [i/56 for i in range(56)]],.016 if z in (.811,.94) else .019,'chased' if z in (.811,.94) else 'brassShadow',6)
    rosette((0,-.545,.896),.144,'coral' if s<0 else 'kingfisher','leaf',9,2)
    for d in (-1,1):
        strand(curve([(0,-.574,.882),(.161*d,-.617,.711),(.493*d,-.609,.682),(.762*d,-.492,.623),(.918*d,-.282,.488)],7),27,.0176,lambda i:'ricePearl' if i%5 else 'chased')
    pearl_drop((0,-.611,.815),.184,.04,gem)
def necklace(s):
    main,contrast,plain,gem=silk_tones(s)
    def pose(a,v=0):
        return ((.262+v*.018)*sin(a),.018-(.281+.018*v)*cos(a),1.843-.048*max(0,cos(a))**2-.038*v)
    for j in [0,1]:
        ringpts=[pose(t*tau,j) for t in samples(54)]
        if j==0:tube(ringpts,.014,'chased',8)
        else:strand(ringpts,33,.018,'ricePearl',end=.973)
    for j in range(-6,7):
        a=j*.172
        p=V(pose(a,1));p.y-=.026
        with at(T(*p)@Rz(a)@Rx(.42)):
            pearl_drop((0,0,.006),.061+.027*cos(a*2),.0145,'chased' if j%2 else gem,8)
    for d in (-1,1):
        for row in (0,1,2):
            pts=[(.209*d,-.039,1.822),((.266+row*.051)*d,-.248,1.697),((.238+row*.069)*d,-.404,1.574-.066*row),(.149*d,-.466-.043*row,1.48-.126*row),(0,-.49-.039*row,1.442-.141*row)]
            path=curve(pts,6)
            if row==0:
                tube(path,.016,'chased',7)
                tube([p+V((.007*d,.0,.037)) for p in path],.0067,'leaf',5)
            else:
                strand(path,17+row*3,.0166 if row==2 else .0133,lambda j:('chased' if j%3==0 else gem) if row==1 else ('chased' if j%5==0 else 'ricePearl'),facets=8)
            if row==2:
                for t in (.604,.762,.888):
                    q=bylen(path,t)
                    pearl_drop(q,.068,.018,'chased' if t!=.762 else gem,8)
    rosette((0,-.494,1.446),.0975,gem,'chased',8,2)
    cabochon((0,-.541,1.291),.048,.068,'coral' if s<0 else 'lapis',n=14)
    cabochon((0,-.566,1.159),.062,.078,gem,n=14)
    pearl_drop((0,-.587,1.09),.105,.0268,'ricePearl')

