"""负 Y 朝前。用连续面部剖面与起伏雕出眉弓、鼻颊、唇与颏，眼睑另起薄层。"""
from icon_forms import *

class Visage:
    def __init__(self,s):
        self.s=s
        # 高度、半宽、面部前缘、后枕。右像面颊略丰，左像下颌稍长。
        self.profile=[(-.551,.011,-.221,-.201),(-.533,.093,-.303,-.132),(-.508,.155,-.331,-.061),
        (-.456,.226+s*.008,-.35,.05),(-.388,.278+s*.01,-.377,.201),(-.315,.33+s*.013,-.397,.302),
        (-.233,.372+s*.011,-.401,.367),(-.134,.401+s*.009,-.412,.409),(-.061,.415+s*.004,-.416,.425),
        (.051,.425,-.421,.446),(.159,.426,-.423,.452),(.238,.424,-.41,.439),(.36,.404,-.381,.423),
        (.453,.364,-.323,.378),(.529,.309,-.242,.32),(.602,.215,-.141,.245),(.648,.112,-.048,.15),(.664,.006,.031,.038)]
    def depth(self,x,z):
        a=abs(x);s=self.s
        def g(i,j,p,q):return exp(-((a-i)/p)**2-((z-j)/q)**2)
        # 柔和颧部和泪沟、眼窝、眉弓，鼻根连续过渡到眉间。
        d=.028*g(.234,-.136,.125,.107)+.012*g(.237,-.229,.155,.137)
        d+=.018*g(.164,.075,.148,.06)+.007*g(.029,.14,.122,.113)
        d-=.031*g(.166,-.011,.108,.051)+.014*g(.318,.004,.076,.087)
        d+=.017*g(.181,-.009,.083,.033)+.004*g(.176,-.073,.104,.032)
        # 鼻脊、鼻端、鼻翼与鼻小柱。
        d+=.031*g(0,.012,.066,.134)+(.057-.004*s)*g(0,-.091,.049,.118)
        d+=.063*g(0,-.146,.062,.04)+.021*g(0,-.178,.024,.028)
        d+=.045*g(.068,-.159,.031,.032)-.009*g(.092,-.178,.017,.031)
        d-=.011*g(.051,-.183,.023,.013)+.008*g(.012,-.207,.058,.017)
        # 人中、口轮匝肌、两侧唇角和圆润下颏。
        d+=.032*g(.002,-.261,.14,.077)+.009*g(.022,-.227,.013,.026)
        d-=.008*g(0,-.229,.012,.032)+.009*g(.124,-.267,.022,.02)
        d+=.018*g(0,-.289,.099,.034)-.012*g(0,-.339,.084,.029)
        d+=.035*g(.002,-.41,.134,.082)
        return d
    def surface(self,x,z):
        rx,front,back=interp(self.profile,z)
        c=sqrt(max(0,1-(x/rx)**2))
        return mix(front,back,.5-.5*c)-self.depth(x,z)*min(1,c*2)
    def p(self,x,z,h=.001):
        return V((x,self.surface(x,z)-h,z))
    def head(self):
        rows=[]
        # 鼻、口及眼睑区域使用更密的纬线。
        heights=np.concatenate([np.linspace(a,b,n,endpoint=False) for a,b,n in [(-.551,-.365,17),(-.365,-.08,59),(-.08,.121,38),(.121,.376,19),(.376,.665,14)]])
        angles=[pi*((2*t-1)*.554+(2*t-1)**3*.446) for t in [i/172 for i in range(172)]]
        for z in heights:
            rx,front,back=interp(self.profile,z)
            row=[]
            for a in angles:
                x=rx*sin(a);c=cos(a)
                y=mix(front,back,.5-.5*c)-self.depth(x,z)*clamp(c*2)
                row.append((x,y,z))
            rows.append(row)
        shell(rows,'enamelFace',projection=lambda p:(.5+p[0]/1.2,(p[2]+.67)/1.4))
    def eyes(self,side):
        s=self.s;d=side;dx=.222 if s<0 else .209
        def pts(t):
            # 内眦、外眦有高差。眼睛微启，瞳孔藏在上睑下。
            x=.064+dx*t
            h=sin(t*pi)**.894
            lo=-.044+.017*t-.026*h+.007*t**4+.003*s
            hi=lo+(.020-.002*s)*h*(1.032-.12*t)
            return x,lo,hi,h
        def eye(t,v,r=0):
            x,lo,hi,h=pts(t)
            return self.p(x*d,mix(lo,hi,v),.003+r+.007*h+.002*h*sin(v*pi))
        grid([[eye(t,v) for t in samples(32)] for v in samples(6)],'sclera',flip=d<0)
        for cut,ma,add in [(.182,'underglaze',.0016),(.144,'pupil',.0024)]:
            center=.437+s*.012+d*.025
            rows=[[eye(center+cut*(u*2-1)*(1-.177*(1-v)**2),.012+.982*v,add) for u in samples(12)] for v in samples(6)]
            grid(rows,ma,flip=d<0)
        ball(eye(.39+s*.018+d*.073,.62,.005),(.0048,.003,.0027),'ricePearl',9,5)
        for which in [-1,1]:
            # 眼盖从睫线向眼窝收薄。下睑处的细窄反光。
            rows=[]
            for v in samples(7):
                row=[]
                for t in samples(32):
                    x,lo,hi,h=pts(t)
                    outer=(.033 if which>0 else .015)*h+.002
                    z=(hi if which>0 else lo)+which*v*outer
                    lift=(.01+.012*sin(v*pi)**.88)*h*(1-v**1.8)+.0018*(1-v*2)
                    row.append(self.p(x*d,z,lift))
                rows.append(row)
            grid(rows,'whiteClay',flip=which*d<0)
        arc=[eye(t,1,.0042) for t in samples(28)]
        arc.extend(self.p(d*(.064+dx+.026*t),-.02+.014*t-.005*t*t+.003*s,.002) for t in (.3,.6,.83,1))
        tube(arc,lambda t:.0059*sin(.023+3.076*t)**.59*(.75+.63*t),'sable',7)
        tube([eye(t,.014,.0029) for t in samples(25)],lambda t:.00194*(.11+sin(t*pi)**.84),'burntSienna',5)
        ridge=[]
        for t in samples(27):
            x,lo,hi,h=pts(t)
            ridge.append(self.p(d*x,hi+.031*h+.003,.0026))
        wick(ridge,.00152,'burntSienna',5,1)
        # 眉尾收锋，内缘按眉骨切线扫开。
        def brow(t):
            x=d*(.043+.291*t)
            z=.081+.046*sin(t*pi*.932)+.019*t+.006*s*sin(t*pi)-.031*t**4
            w=.0134*(.07+sin(pi*t**.707)**.64)*(.999-.325*t)
            return x,z,w
        for j in (0,1):
            rows=[]
            for v in samples(4):
                row=[]
                for t in samples(36):
                    x,z,w=brow(t)
                    z+=(2*v-1)*w*(1+.198*(1-j))
                    row.append(self.p(x,z,.0025+j*.002+.0021*sin(v*pi)))
                rows.append(row)
            grid(rows,'burntSienna' if j==0 else 'sable',flip=d<0)
        for j in range(6):
            q=j*.025
            ptsL=[]
            for t in samples(5):
                x,z,w=brow(.016+q+.062*t)
                ptsL.append(self.p(x,z-w*.67+.027*t*(1-.078*j),.0054))
            wick(ptsL,.0011,'sable',4,1)
    def lips(self):
        s=self.s
        def lip(t):
            a=abs(t);u=1-a*a
            seam=-.282+.006*exp(-((a-.41)/.255)**2)+(.019+.003*s)*a*a
            top=seam+u**.74*(.019+.0093*exp(-((a-.274)/.182)**2))
            low=seam-u**.823*(.025+.0065*exp(-(a/.498)**2))
            return t*(.109+s*.003),low,seam,top
        for side in (-1,1):
            rows=[]
            for v in samples(8):
                row=[]
                for u in samples(48):
                    t=2*u-1
                    x,low,h,top=lip(t)
                    z=mix(h,low if side<0 else top,v)
                    depth=.0013+(.0058*(1-v)+(.012 if side<0 else .0086)*sin(v*pi))*(1-t*t)
                    row.append(self.p(x,z,depth))
                rows.append(row)
            grid(rows,'cinnabar' if side>0 else 'rouge',flip=side<0)
        tube([self.p(x,h,.0017+.006*(1-(x/.115)**2)) for x,lo,h,hi in (lip(2*t-1) for t in samples(50))],
          lambda t:.0011+.00159*sin(t*pi),'underglaze',6)
        for d in (-1,1):
            nasal=[self.p(x*d,z,.0018) for x,z in [(.031,-.181),(.043,-.176),(.055,-.174),(.068,-.175),(.075,-.18)]]
            wick(nasal,.0049,'underglaze',7,4)
            rim=[self.p(x*d,z,.0009) for x,z in [(.077,-.183),(.09,-.177),(.094,-.162),(.088,-.15)]]
            wick(rim,.00093,'burntSienna',5,4)
    def ear(self,d):
        with at(T(.412*d,.019,-.042)@Rz(.668*d)@Ry(-d*.085)):
            # 长耳垂、外耳轮、对耳轮和内耳窝。
            pts=[(-.278,.011),(-.262,.047),(-.197,.06),(-.114,.06),(-.04,.079),(.064,.095),(.119,.076),(.147,.049),(.155,.004)]
            rows=[]
            for t in samples(24):
                z=-.278+.433*t
                w,=interp(pts,z)
                row=[]
                for j in range(24):
                    a=tau*j/24;u=cos(a)
                    row.append((d*(.012+.049*t-.026*sin(1.4*pi*t)+w*sin(a)), -.815*w*u+.021*max(0,u)**4*exp(-((z-.019)/.09)**2),z))
                rows.append(row)
            shell(rows,'whiteClay',flip=d<0)
            trim([(d*x,y,z) for x,y,z in [(-.007,-.052,.039),(.009,-.06,.115),(.067,-.056,.134),(.129,-.049,.076),(.105,-.054,-.028),(.056,-.047,-.118),(.048,-.046,-.181)]],lambda t:.016*(1.28-.74*t),'whiteClay',7,5)
            trim([(d*x,y,z) for x,y,z in [(.015,-.049,.076),(.068,-.066,.052),(.066,-.058,-.009),(.03,-.044,-.067),(.018,-.038,-.104)]],lambda t:.012*(.125+sin(t*pi)),'warmClay',6,4)
            ball((.04*d,-.049,-.193),(.033,.026,.033),'chased',10,7)
            ring((d*.042,-.029,-.261),.075,.0095,'chased','xz',25,6)
            for j in range(5):
                t=pi*(.986+j*.254)
                ball((d*.042+.075*cos(t),-.03,-.261+.075*sin(t)),.015,'ricePearl',7,5)
            pearl_drop((.042*d,-.029,-.335),.117,.032,'kingfisher' if self.s<0 else 'coral')


    def hair(self):
        s=self.s
        def hairline(a):
            # 鬓角落在耳前。中缝以下留出额心与眉间。
            ca=cos(a)
            w=min(abs(a%tau),abs(a%tau-tau))
            return -.138+.458*ca-.067*exp(-(w/.186)**2)-.078*exp(-((w-1.217)/.143)**2)+.005*s
        def p(a,t):
            z0=hairline(a);z=mix(z0,.65,t)
            rx,f,b=interp(self.profile,z)
            ca=cos(a)
            v=.003+.049*(1-exp(-t*14))+.013*(1-ca)
            x=(rx+v)*sin(a)
            y=(b+f)*.5-((b-f)*.5+v)*ca+.011*t
            return V((x,y,z))
        shell([[p(tau*i/116,t) for i in range(116)] for t in samples(22)],'indianInk')
        for d in (-1,1):
            for j in range(32):
                a0=.01+j*.097
                def loc(t):
                    a=(a0+(.186+.189*cos(a0))*(1-exp(-a0*5))*sin(t*1.74)+.051*(1-exp(-a0*5))*sin(t*pi*1.39))*d
                    q=p(a,t)
                    return q+V((sin(a),-cos(a),.264))*.0018
                path=[loc(t) for t in samples(14)]
                tube(path,lambda t:(.022+sin(j*1.62)*.004)*(sin(.006+t*pi*.983)**.643),'indianInk' if j%3 else 'sable',7)
                if j<15:
                    tube([p(d*(a0+.043+(.186+.189*cos(a0))*sin(t*1.74)+.061*sin(t*pi*1.39)),t)+V((d*sin(a0),-cos(a0),0))*.008*sin(t*pi) for t in samples(14)],lambda t:.004*(.1+sin(t*pi)),'hairLine',5)
            # 鬓发、颔下侧缕
            for j in range(3):
                wick([(x*d,y-j*.006,z-j*.019) for x,y,z in [(.323,-.285,.298),(.399,-.196,.188),(.4,-.146,.063),(.378,-.166,-.007),(.396,-.092,-.069)]],.025-.005*j,'indianInk' if j!=1 else 'sable',8,5)
            for j in range(3):
                lock=[(.289,.171,.351),(.432,.152,.051),(.392,.144,-.212),(.352,.121,-.414),(.428,.068,-.569),(.458,-.036,-.674),(.412,-.19,-.803),(.46,-.298,-.932),(.529,-.331,-.938),(.548,-.356,-.891),(.525,-.371,-.875)]
                trim([(d*(x+j*.025),y+.021*j,z+.051*j) for x,y,z in lock],lambda t:.036*(1.026-t**1.526),'indianInk' if j!=1 else 'sable',8,6)
        # 盘髻分层，以弯曲的发缕围出轮廓。
        bun=[(.327,.411,.413),(.573,.386,.363),(.686,.289,.276),(.749,.239,.216),(.884,.296,.271),(.981,.27,.243),(1.091,.195,.173),(1.155,.003,.004)]
        h=.951 if s==1 else 1.051
        with at(T(0,.086,0)@S(1,1,h)):
            lathe((0,0,0),[(z,*interp(bun,z)) for z in np.linspace(.327,1.155,34)],'indianInk',33)
            for j in range(29):
                path=[]
                for t in samples(18):
                    a=tau*j/29+1.107*t+.106*sin(t*pi*2)
                    z=.452+.694*t
                    x,y=interp(bun,z)
                    path.append((x*cos(a),y*sin(a),z))
                tube(path,lambda t:.026*(.117+sin(t*pi)**.552),'sable' if j%3==1 else 'indianInk',6)
            for z,r in [(.738,.258),(.777,.271)]:
                ring((0,0,z),r,.019,'chased','xy',32,6)
    def forehead(self):
        p=self.p(0,.127,.004)
        if self.s<0:
            with at(T(*p)):
                cabochon((0,-.001,0),.022,.029,'coral',n=14)
                for d in (-1,1):
                    wick([(d*.018,0,.022),(d*.029,-.002,.029),(d*.034,.002,.048)],.004,'cinnabar',6,5)
        else:
            with at(T(*p)):
                for k in (-1,0,1):
                    with at(Ry(k*.635)):petal(.0085,.048 if not k else .039,.006,'cinnabar',None)
                ball((0,-.002,-.008),.008,'chased',9,5)
    def make(self):
        self.head()
        self.hair()
        self.forehead()
        self.lips()
        for side in (-1,1):
            self.eyes(side)
            self.ear(side)

