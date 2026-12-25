"""挑杆、绳结和灯座。吊线由上环落到挂点，曲瓣由托座外沿翻起。"""
from icon_forms import *
def join(c,r,style,to=None,length=.26,detail=False):
    center=V(c)
    foot=center+V((0,0,r*(1.621 if style==1 else 1.393)))
    top=V(to) if to is not None else foot+V((0,0,length))
    span=(top-foot).length
    if span<.005:return
    axis=(top-foot).normalized()
    rod(foot,top,.023*r,'twine',7 if detail else 5)
    for p in [foot,top-.084*r*axis]:
        rod(p,p+axis*.092*r,r*.043,'oldgold',9 if detail else 6)
    if detail:
        a=axis.orthogonal().normalized()
        b=axis.cross(a)
        for i in range(2):
            tube([foot+t*(top-foot)+r*.017*(a*cos(2*pi*8*t+i*pi)+b*sin(2*pi*8*t+i*pi)) for t in samples(45)],r*.011,'chased' if i==0 else 'silk',5)
        ring(top,.056*r,.012*r,'chased','xz',17,6)
def lotus_seat(c,r,style,rich=False):
    # 座足中心与灯底小金箍相接。两道唇口在外瓣之间露出。
    with at(T(*c)@S(r)@T(0,0,-(1.25 if style==1 else 1))):
        n=72 if rich else 16
        profile=[(-.457,.073),(-.408,.168),(-.341,.21),(-.273,.277),(-.227,.426),(-.163,.634),(-.114,.763),(-.087,.764),(-.073,.724),(-.122,.599),(-.182,.264),(-.178,.021)]
        lathe((0,0,0),profile,'brassShadow',n)
        for z,w,d,ma in [(-.335,.223,.029,'oldgold'),(-.143,.712,.026,'chased'),(-.077,.741,.021,'leaf')]:
            ring((0,0,z),w,d,ma,k=n,n=6 if rich else 4)
        for k in range(12 if rich else 8):
            with at(Rz(k*tau/(12 if rich else 8))):
                line=lambda t:V((0,-.243-.525*(1-(1-t)**1.32),-.327+.285*t+.106*t**6))
                rows=[]
                for t in samples(15 if rich else 4):
                    w=.184*(.044+sin(t*pi)**.71)
                    rows.append([line(t)+V((w*(2*u-1),-.063*(1-abs(2*u-1))**1.68*sin(t*pi),.024*(2*u-1)**2)) for u in samples(8 if rich else 4)])
                grid(rows,'carmine' if k%2 else 'teal')
                tube([row[len(row)//2] for row in rows],.013,'chased',6)
                for j in [0,-1]:
                    tube([row[j] for row in rows],.009,'gold',4)
                if rich:
                    for sign in [-1,1]:
                        for atrow in (6,9,12):
                            wick([rows[atrow-4+i][4+sign*i] for i in range(5)],.0053,'leaf',5,3)
                    cabochon(line(.817)+V((0,-.042,0)),.042,.046,'coral' if k%2 else 'kingfisher','oldgold',14)
