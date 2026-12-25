"""汴京灯棚的彩枋、金书门额及隔扇。局部正面朝负 Y。"""
from icon_forms import *
from eave_fittings import carved_block as block, foil_petals, ring
import mesh as core
from functools import lru_cache

@lru_cache(maxsize=1)
def inscription_data():
    return json.loads((ROOT/'art/paint/lintels.json').read_text())

def nameboard(c,w,h,index):
    glyphs=inscription_data()[index]
    with at(T(*c)):
        # 牌心嵌进髹漆外框。背面两道穿带与柱间的横枨接合。
        block((0,0,0),(w+.147,.189,h+.145),'beam',.031)
        block((0,-.092,0),(w+.055,.072,h+.049),'oldgold',.014)
        block((0,-.122,0),(w,.044,h),'tablet',.009)
        for s in [-1,1]:
            block((0,.156,s*h*.337),(w+.042,.134,.132),'lacquer',.016)
            for x in [-.392*w,.392*w]:
                block((x,.359,s*h*.337),(.172,.536,.113),'carmine',.012)
                block((x,.275,s*h*.337),(.187,.049,.125),'darkBrass',.008)
            for z,depth,ma,thick in [(.5,.16,'chased',.022),(.471,.151,'oldgold',.01),
                                  (.447,.148,'raisedEdge',.0046)]:
                x=w*.5-h*(.5-z)
                rod((-x,-depth,h*s*z),(x,-depth,h*s*z),thick,ma,12)
                rod((s*x,-depth,-z*h),(s*x,-depth,z*h),thick,ma,12)
            for z in (-1,1):
                # 堆角沿外框折回，内侧留出笔画。
                with at(T(s*(.5*w-.059*h),-.163,z*.437*h)@S(h)):
                    path=[(-.158*s,0,0),(-.155*s,0,-.028*z),(-.087*s,0,-.029*z),(-.087*s,0,-.075*z),(-.125*s,0,-.075*z),(-.125*s,0,-.054*z),(-.036*s,0,-.054*z),(-.036*s,0,-.13*z),(0,0,-.13*z),(0,0,0)]
                    tube(path,.0064,'chased',8)
                    ball((-.035*s,-.009,-.024*z),.012,'leaf',10,6)
                block((s*(w*.5+.033),-.046,z*(.5*h-.019)),(.08,.146,.166),'darkBrass',.01)
            x=s*(.5*w-h*.135)
            tube([(x+xx*h,-.164,zz*h) for xx,zz in ((0,.17),(.069,0),(0,-.17),(-.069,0),(0,.17))],.008,'chased',9)
            rosette((x,-.155,0),.052*h,'kingfisher','chased',8,2)
            for z in [-.218,.218]:
                ball((x,-.151,z*h),(.012*h,.013,.016*h),'chased',12,7)
        faces=0
        for glyph in glyphs:
            for points,polys in glyph:
                start=verts([(a*w,-.144-b*h,z*h) for a,z,b in points])
                for m,*ids in polys:
                    core.mesh.poly([start+j for j in ids],('inscription','raisedEdge','brassShadow')[m],
                                  [(points[j][0]*w*.946,points[j][1]*h*.914+points[j][2]) for j in ids])
                    faces+=len(ids)-2
        core.info.setdefault('tablets',[]).append([index,len(glyphs),faces])

def capital(r,height,close):
    n=48 if close else 20
    d=min(.442,max(.181,r*1.24))
    # 柱础的鼓腹收进地栿，铜箍下方压住石盘。
    lathe((0,0,0),[(0,r*1.434),(.071*d,r*1.434),(.131*d,r*1.507),(.311*d,r*1.507),
          (.377*d,r*1.426),(.431*d,r*1.334),(.518*d,r*1.421),(.67*d,r*1.45),(.773*d,r*1.337),
          (.82*d,r*1.203),(.922*d,r*1.183),(d,r*1.041),(d,.2*r)],'stone',n)
    lathe((0,0,d),[(-.098*d,1.125*r),(0,1.186*r),(.082*d,1.211*r),(.21*d,1.121*r),(.242*d,.972*r)],'oldgold',n)
    for k,rad,thick,ma in ((.346,1.47,.038,'pale'),(.918,1.158,.036,'darkBrass'),(1.101,1.177,.031,'chased')):
        ring((0,0,k*d),rad*r,thick*r,ma,'xy',n,7 if close else 5)
    if not close:return
    for j in range(16):
        with at(Rz(tau*j/16)@T(0,-r*1.403,d*.512)):
            petal(.225*r,.281*d,.037*r,'pale',None,sides=4,steps=5)
            ball((0,.226*r,d*.55),.031*r,'chased',9,5)
    ring((0,0,d*1.381),r*.991,.016*r,'chased','xy',n,6)
    for z in [height-.786,height-.682]:
        ring((0,0,z),r*.928,.036*r,'gold','xy',n,6)

def fenestration(x,y,z,w,h,n,m='window',detail=True):
    # 外皮保留原透光绢的覆盖范围。槛框、心屉及裙板分别退进。
    close=detail or core.mesh.n=='Gallery'
    with at(T(x,y,z)):
        box((0,0,h*.5),(w,.148,h),'carmine',uvbox(0,0,w*.24,h*.316))
        d=w/n
        for i in range(n):
            with at(T(-w*.5+(i+.5)*d,0,0)):
                box((0,-.101,h*.53),(d*.841,.06,.768*h),m,uvbox(i*.239,.03,.46,1.09))
                for sx in [-1,1]:
                    block((sx*d*.445,-.148,h*.521),(d*.073,.111,h*.855),'beam',.009,close)
                    if close:
                        box((sx*d*.402,-.146,h*.521),(.014,.036,h*.773),'darkBrass')
                block((0,-.173,h*.544),(.041,.074,.758*h),'lacquer',.008,close)
                for k in (.292,.73,.842):
                    block((0,-.16,h*k),(.905*d,.069,.061),'beam',.006,close)
                if close:
                    for k in [-1,1]:
                        box((.253*d*k,-.148,h*.523),(.024,.038,h*.403),'beam')
                    for f in (.224,.787):
                        half=min(.241*d,.062*h)
                        for k in [-1,1]:
                            c=k*d*.212
                            for s in (-1,1):
                                beam((c-.201*d,-.163,h*f),(c,-.163,h*f+half*s),.025,.027,'beam')
                                beam((c,-.163,h*f+half*s),(c+.201*d,-.163,h*f),.025,.027,'beam')
                    block((0,-.107,h*.081),(.762*d,.063,h*.097),'lacquer',.009)
                    block((0,-.139,h*.081),(.671*d,.042,h*.071),'redLinen',.008)
                    for k in [-1,1]:
                        box((0,-.18,h*(.52+.084*k)),(.85*d,.049,.029),'beam')
                    if detail:
                        with at(T(0,-.197,h*.52)):
                            ring((0,0,0),d*.159,.017,'oldgold','xz',28,6)
                            foil_petals((0,0,0),8,.036*d,.116*d,'chased',1)
                            cabochon((0,-.006,0),.042*d,.049*d,'kingfisher','chased',10)
        for f,t,ma in [(.128,.094,'beam'),(.165,.021,'oldgold'),(.91,.082,'beam'),(.941,.033,'chased')]:
            block((0,-.142,h*f),(w+.029,.131,t),ma,.01,close)
        if close:
            for i in range(n+1):
                for f in (.129,.907):
                    ball((w*(i/n-.5),-.211,h*f),(.028,.011,.028),'oldgold',9,5)

def tie_columns(w,d,h,storey,elaborate):
    # 下层檐后留出退台。上层平座落到四向束腰，防止仰视透天。
    top=storey-.082
    height=top-h+.029
    box((0,0,h-.02+height*.5),(w*.738,d*.73,height),'beam',uvbox(0,0,w*.21,height*.28))
    for s in [-1,1]:
        for t in [-1,1]:
            px,py=s*.37*w,t*.37*d
            rod((px,py,h-.046),(px,py,top),.152,'vermilion',20,.141)
            for z in [.181,.272]:
                rod((px,py,top-z),(px,py,top-z+.042),.183,'gold',16)
    for i in range(4):
        with at(Rz(i*pi/2)):
            ww,dd=(d,w) if i%2 else (w,d)
            for u in range(-3,4):
                x=u*.113*ww
                beam((x,-dd*.355,h+.126),(x,-dd*.412,top-.117),.12,.171,'vermilion')
                if elaborate:
                    block((x,-dd*.397,top-.211),(.273,.486,.218),'teal',.013)
                    block((x,-dd*.412,top-.116),(.365,.534,.062),'oldgold',.009)
            for t,ma,height in [(-.292,'carmine',.125),(-.21,'oldgold',.037),(-.119,'teal',.143),(-.032,'chased',.031)]:
                block((0,-dd*.389,top+t),(.826*ww,.349,height),ma,.011,elaborate)

def lintel_at(x,y,z,width,depth,height):
    # 彩枋两个侧面均有嵌线，梁底包角一直折到背面。
    with at(T(x,y,z)):
        block((0,0,0),(width,depth,height),'teal',.017)
        for s in (-1,1):
            with at(Rz(0 if s==1 else pi)@T(0,-depth*.5,0)):
                for delta in (-.39,.39):
                    rod((-.5*width,0,height*delta),(.5*width,0,height*delta),.015,'chased',8)
                n=2*int(width/1.06)+1
                for i in range(n):
                    half=width/(2*n)
                    with at(T((i-.5*(n-1))*half*2,-.005,0)):
                        points=[(-half,0),(-.63*half,.254*height),(.63*half,.254*height),(half,0),
                                (.63*half,-.254*height),(-.63*half,-.254*height),(-half,0)]
                        tube([(u,0,v) for u,v in points],.009,'oldgold',7)
                        for d in (-1,1):
                            ball((d*.37*half,-.002,0),(.194*half,.012,height*.048),'oldgold',10,5)
                        if i%3==1:
                            rosette((0,0,0),height*.18,'coral','chased',8)
                        else:cabochon((0,-.001,0),.029,.043,'kingfisher','chased',10)
                for s0 in (-1,1):
                    px=width*.458*s0
                    block((px,0,0),(.064,.038,height*1.017),'oldgold',.006)
                    for d in (-1,1):
                        ball((px,-.019,d*.245*height),.017,'chased',10,6)
        for s in (-1,1):block((width*.458*s,0,-.5*height),(.064,depth+.034,.038),'oldgold',.007)

def knotted_post(h,r):
    # 小灯杆的覆莲、收束铜环与系绳座。灯身正下方保留承口。
    block((0,0,.14),(.508,.508,.28),'stone',.042)
    block((0,0,.281),(.472,.472,.068),'darkBrass',.014)
    lathe((0,0,0),[(.296,.221),(.32,.237),(.38,.225),(.439,.166),(.465,.154),(.511,.17),(.533,.16),(.651,.113),(.713,.122),(.77,.114),
                    (h-.526,.083),(h-.407,.095),(h-.339,.122),(h-.291,.134),(h-.225,.123),(h-.213,.098),(h-.123,.083),(h,.091)],'carmine',32)
    for z,rad,depth in [(.318,.229,.022),(.455,.16,.013),(.524,.165,.019),(.657,.126,.01),
                    (.719,.123,.012),(h-.376,.109,.007),(h-.325,.132,.009),(h-.239,.13,.014),(h-.094,.093,.017)]:
        ring((0,0,z),rad,depth,'chased','xy',32,7)
    for i in range(12):
        with at(Rz(i*tau/12)):
            ball((0,-.131,h-.282),(.016,.009,.023),'kingfisher' if i%2 else 'chased',10,6)
            with at(T(0,-.182,.341)@Rx(.485)):
                petal(.046,.121,.059,'oldgold','leaf',sides=4,steps=6)
    for s in (-1,1):
        for side in (-1,1):
            ball((.178*s,.178*side,.31),.018,'brassShadow',10,6)
    lathe((0,0,h),[(-.36*r,.084),(-.32*r,.123),(-.27*r,.146),(-.24*r,.131),(-.2*r,.145),
                (-.17*r,.161),(-.1*r,.177),(-.074*r,.163),(-.06*r,.103)],'oldgold',36)

def street_eaves():
    # 逐层补廊檐下的横披与灯座，梁头挨着下层的暗面。
    for level in range(2):
        z=4.48+4.18*level
        block((0,-3.574,z+.041),(13.81,.242,.169),'carmine',.016)
        for i in range(17):
            u=(i-8)*.805
            block((u,-3.162,z+.014),(.108,1.02,.136),'beam',.012)
            block((u,-3.666,z-.019),(.148,.164,.071),'teal',.012)
            rod((u,-3.713,z-.028),(u,-3.769,z-.028),.038,'gold',14,.029)
        for h in [-.011,.087]:
            rod((-6.9,-3.695,z+h),(6.9,-3.695,z+h),.009,'oldgold',7)
        for j in range(9):
            x=(j-4)*1.53
            stem=z+(.081 if level else .04)
            d=1 if level else 0
            railY=-3.82 if d else -3.814
            rod((x,-3.564,stem),(x,railY-.047,stem),.027,'brassShadow',14,.022)
            ring((x,railY,stem),.043,.009,'chased','xz',20,7)
            for w in (-.06,.06):
                rod((x+w,-3.57,stem-.09),(x,-3.764,stem),.012,'chased',8)

def veranda_post(s,y):
    x=s*24.1
    rod((x,y,.05),(x,y,10.56),.113,'carmine',24,.084)
    with at(T(x,y,0)):
        capital(.113,10.56,False)
        for z in (6.4,9.8):
            rod((0,0,z-.107),(0,0,z+.123),.109,'teal',20)
            for d in (-.097,0,.121):ring((0,0,z+d),.108,.012,'chased','xy',22,6)
            for j in [-1,1]:ring((0,.123*j,z),.061,.014,'oldgold','xz',20,6)
        lathe((0,0,10.542),[(-.068,.089),(-.047,.145),(.016,.13),(.069,.101),(.104,.077),(.204,.143),(.245,.117),(.352,.008)],'oldgold',28)
        ring((0,0,10.541),.135,.01,'chased','xy',24,6)


def underside(w,h,chief):
    # 底面在阑额金边以下。画格暗红退底，外梁出榫，中心八瓣浅井仅占一进。
    z=h-.653
    with at(T(0,0,z)):
        pitch=w/(7 if chief else 5)
        cols=3 if chief else 2
        block((0,0,-.019),(w+.19,4.116,.058),'beam',.014)
        for y in [-2.033,-.004,.27,2.033]:
            thick=.153 if abs(y)>2 else .092
            block((0,y,-thick*.56),(w+.173,.151,thick),'teal',.012)
            for s in [-1,1]:
                rod((-.49*w,y+.057*s,-thick),(w*.49,y+.057*s,-thick),.01,'chased',8)
        for j in range(-cols,cols+1):
            x=j*pitch
            for s in [-1,1]:
                if j==0 and s<0:continue
                y=-.988 if s<0 else 1.124
                for k in [-1,1]:
                    p=y+k*.419
                    with at(T(x,p,-.045)@Rx(pi/2)):
                        block((0,0,0),(pitch*.873,.037,.751),'jade' if (j+k)%2 else 'carmine',.011)
                        block((0,-.022,0),(pitch*.765,.037,.654),'lacquer',.012)
                        path=[(u*pitch*.386,-.051,v*.317) for u,v in [(-.78,1),(.78,1),(1,.73),(1,-.73),(.78,-1),(-.78,-1),(-1,-.73),(-1,.73),(-.78,1)]]
                        tube(path,.009,'oldgold',6)
                        for t in [-1,1]:
                            for d in [-1,1]:
                                pts=[(t*(.118+.227*v)*pitch,-.049,d*(.183*sin(pi*v)+.019)) for v in samples(10)]
                                tube(pts,.009,'chased',6)
                        rosette((0,-.036,0),.179,'coral' if (j+k)%2 else 'kingfisher','oldgold',8)
        for i in range(-cols-1,cols+1):
            x=(i+.5)*pitch
            block((x,0,-.074),(.112,4.082,.101),'vermilion',.009)
            for s in [-1,1]:
                rod((x+s*.037,-2.017,-.125),(x+s*.037,2.017,-.125),.0087,'chased',7)
            for y in [-1.805,-.168,.53,1.815]:
                block((x,y,-.118),(.133,.078,.049),'oldgold',.007)
                ball((x,y,-.145),(.025,.023,.012),'chased',10,5)
        with at(T(0,-.997,-.058)@Rx(pi/2)):
            for q in [-1,1]:
                block((0,-.044,q*.804),(pitch,.096,.233),'teal',.014)
                for i in [-1,1]:rosette((i*.319,-.096,q*.804),.092,'coral','chased',8)
            # 八角内外框以弯卷的短栱相接。井心叠莲，花叶留出纱地。
            for r,dy,width,ma,n in [(.631,.049,.055,'vermilion',8),(.606,.109,.017,'chased',8),
                    (.523,.057,.038,'teal',8),(.489,.087,.016,'chased',8),(.385,.039,.012,'oldgold',72),
                    (.314,.049,.016,'chased',72)]:
                for i in range(n):
                    a=tau*(i+.5)/n
                    b=tau*(i+1.5)/n
                    p=(r*cos(a),-dy,r*sin(a))
                    q=(r*cos(b),-dy,r*sin(b))
                    if n==8:
                        beam(p,q,width*2.01,width*2,ma)
                        ball(p,width*1.132,ma,14,8)
                    else:rod(p,q,width,ma,9,caps=False)
            for i in range(8):
                with at(Ry(tau*i/8)):
                    block((0,-.099,.52),(.127,.066,.071),'oldgold',.008)
                    block((0,-.089,.496),(.073,.067,.162),'carmine',.008)
                    ball((0,-.126,.508),.021,'chased',10,6)
                    for s in [-1,1]:
                        tube(curve([(.02*s,-.092,.409),(.121*s,-.101,.497),(.173*s,-.094,.412),(.112*s,-.083,.398),(.118*s,-.078,.44)],5),.01,'chased',7)
            foil_petals((0,-.025,0),12,.063,.292,'chased',2)
            rosette((0,-.107,0),.164,'kingfisher','chased',8,2)
    # 两侧屏风靠原墙内侧。暗色绢面让入口的灯列保有高光。
    for side in [-1,1]:
        with at(T(side*(w*.5-.031),.018,.036)@Rz(-side*pi/2)):
            high=z-.197
            block((0,.014,.5*high),(3.336,.167,high),'beam',.021)
            block((0,-.077,.902),(2.969,.149,1.397),'carmine',.022)
            for j in [-1,0,1]:
                block((j*.926,-.169,.891),(.803,.05,1.181),'redLinen',.015)
                block((j*.926,-.198,.896),(.667,.049,1.01),'tablet',.016)
                rosette((j*.926,-.234,.91),.213,'kingfisher','oldgold',8,2)
            fenestration(0,-.101,1.502,2.896,high-1.533,4,'redLinen',True)
            for t in (.175,1.563,high-.126):
                block((0,-.172,t),(3.388,.202,.151),'teal',.018)
                for d in [-1,1]:rod((-1.648,-.277,t+d*.051),(1.648,-.277,t+d*.051),.012,'chased',8)
            for j in [-1,1]:
                with at(T(0,0,high)@Rz(pi if j>0 else 0)):
                    for t in (0,.051):
                        path=curve([(-1.509,-.189-t,-.921),(-1.289,-.212-t,-.518),(-.938,-.217-t,-.153),(-.747,-.216-t,-.205),(-.723,-.209-t,-.359),(-.868,-.212-t,-.367),(-.841,-.209-t,-.283)],6)
                        tube(path,.049 if t==0 else .011,'teal' if t==0 else 'chased',10)
def framed_panel(x,y,z,w,h):
    # 木画框围住绢画。灯柱处以钉帽收口。
    with at(T(x,y,z)):
        for s in [-1,1]:
            for offset,r,ma in [(.004,.027,'beam'),(-.021,.009,'chased')]:
                u=w*.5+offset;v=h*.5+offset
                rod((s*u,-.011,-v),(s*u,-.011,v),r,ma,8)
                rod((-u,-.011,s*v),(u,-.011,s*v),r,ma,8)
            for k in [-1,1]:
                u=s*(w*.5-.079);v=k*(h*.5-.077)
                tube([(u-.12*s,-.033,v+.072*k),(u+.063*s,-.033,v+.072*k),(u+.063*s,-.033,v-.115*k)],.019,'oldgold',7)
                ball((u+.036*s,-.047,v+.044*k),.026,'chased',10,5)

def corner_bay(x):
    with at(T(x,5.4,0)):
        # 侧门外廊跨过门道，支脚在门柱外，两端的短斜撑承托平座。
        for y in (-2.573,2.551):
            block((0,y,7.721),(7.031,.315,.438),'beam',.023)
            for side in (-1,1):
                for v in (7.618,7.848):
                    rod((-3.403,y+side*.162,v),(3.403,y+side*.162,v),.014,'oldgold',8)
            block((0,y,7.992),(7.118,.424,.159),'teal',.021)
        for side in (-1,1):
            xx=side*3.239
            block((xx,0,7.762),(.326,5.494,.479),'beam',.026)
            for y in (-1.506,1.481):
                block((xx,y,6.242),(.297,.343,2.668),'vermilion',.017)
                block((xx,y,4.928),(.409,.454,.161),'oldgold',.018)
                if side*x>0:
                    rod((xx,y,0),(xx,y,4.924),.19,'carmine',26)
                    with at(T(xx,y,0)):capital(.19,4.924,True)
                else:
                    block((xx-side*.64,y,4.873),(1.623,.431,.177),'teal',.017)
                for dy in [-1,1]:
                    beam((xx,y,6.491),(xx,y+dy*.847,7.572),.169,.192,'oldgold')
        for i in range(-4,5):
            block((i*.768,0,7.891),(.145,5.739,.144),'carmine',.009)
        for k in range(4):
            x0=(k-1.5)*1.429
            rod((x0,-2.48,12.244),(x0,-3.891,12.244),.039,'oldgold',14)
            ring((x0,-3.87,12.24),.048,.009,'chased','yz',18,6)

def crown_light():
    core.info['crown']={'layers':2,'petals':36}
    lathe((0,0,0),[(-1.166,.117),(-.415,.105),(-.196,.164),(-.163,.21),(-.048,.242),(.131,.192),
         (.237,.316),(.456,.499),(.486,.503),(.553,.414),(.592,.109)],'oldgold',48)
    for z,r in [(-.216,.167),(-.043,.237),(.108,.208),(.236,.325),(.484,.499)]:
        ring((0,0,z),r,.022,'chased','xy',48,8)
    for k in range(2):
        for i in range(18):
            with at(Rz((i+k*.5)*tau/18)@T(0,-.292,.188+k*.137)@Rx(.729-.229*k)):
                rows=petal(.147,.836-.111*k,.121,'gilt' if k else 'teal','chased',sides=10,steps=13)
                for index in (0,-1):tube([row[index] for row in rows],.01,'chased',7)
                cabochon((0,-.108,.51),.035,.07,'coral','chased',12)

