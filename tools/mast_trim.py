"""挑灯角柱、饰箍、竿头和分丝穗。半径与挑灯原有的防碰范围一致。"""
from icon_forms import *
def braid(c,d,r,strands=2):
    a=V(c);v=V(d)-a
    axis=unit(v);x=axis.orthogonal().normalized();y=axis.cross(x)
    for j in range(strands):
        pts=[]
        for t in samples(34):
            q=5*t*tau+j*tau/strands
            pts.append(a+t*v+r*(cos(q)*x+sin(q)*y)*.47)
        tube(pts,r*.575,'twine' if j else 'brassShadow',5)
def pendant(x,y,h):
    # 六棱角花和灯足由通用原型承担。长穗从灯底束带继续延伸。
    with at(T(x,y,h-.456)@Rz(x*.132)):
        # 铜套包住原有的短穗末端，莲珠分开内外两束垂丝。
        lathe((0,0,0),[(-.781,.061),(-.732,.063),(-.704,.046),(-.642,.052),(-.611,.039)],'claret',20)
        for j in range(8):
            with at(Rz(tau*j/8)@T(0,-.058,-.77)):
                petal(.023,.093,.02,'oldgold','chased',steps=5,sides=4)
        for k in (-1,1):
            tube(curve([(0,-.058,-.527),(.089*k,-.04,-.629),(0,-.082,-.742),(-.083*k,-.063,-.627),(0,-.059,-.562)],5),.0112,'chased' if k>0 else 'silk',6)
        ball((0,-.065,-.641),.041,'kingfisher',10,6)
        for z in [-.714,-.736,-.774]:
            ring((0,0,z),.065,.008,'chased','xy',16,5)
        # 分股装饰的外包络不超过 r=0.111。
        for j in range(24):
            a=j*tau/24
            x0=.093+.004*sin(a*5);end=-1.63+.054*cos(j*2.34)
            pts=[]
            for t in samples(8):
                r=.058*(1-t)+x0*t+.005*sin(t*pi*3+a)
                phi=a+.131*t+.089*sin(pi*t)
                pts.append((r*cos(phi),r*sin(phi),mix(-.766,end,t)))
            tube(pts,.009 if j%4==0 else .012,'chased' if j%6==0 else 'kiteRed' if j%2 else 'silk',5)
def joints(x,y,h,j,span):
    # 横桁铜包边、抱箍、楔销以及缠绳。
    with at(T(x,y,h)):
        rad=.251-.026*j
        rod((0,0,-.156),(0,0,.151),rad,'teal',19)
        for z in [-.147,-.096,.098,.146]:
            ring((0,0,z),rad,.014,'chased','xy',21,5)
        cabochon((0,-rad-.018,0),.095,.09,'coral','chased',11)
        for d in (-1,1):
            for z in [-.049,.048]:
                rod((rad*d,-.087,z),(span*d,-.087,z),.012,'vermilion',5)
            for t in [.351,.388,.463,.558*span-.109,.558*span+.109,span-.127,span-.079]:
                rod((t*d,0,0),((t+.022)*d,0,0),.118,'chased',9)
            braid((.114*d,0,.942),(span*d,-.003,.027),.027)
            ball((span*d,0,.032),.101,'chased',12,8)
            ball(((span+.071)*d,0,.041),.056,'coral',11,6)
            # 与提线同心的独立吊环。
            hook=span*.558*d
            ring((hook,0,-.024),.069,.011,'brassShadow','yz',15,6)
def cap(x,y,h):
    with at(T(x,y,h)):
        lathe((0,0,0),[(-.297,.098),(-.255,.202),(-.176,.118),(-.086,.202),(.024,.184)],'chased',16)
        for a in range(9):
            with at(Rz(a*tau/9)@T(0,-.168,-.161)@Rx(.285)):
                petal(.076,.31,.072,'teal','chased',steps=6,sides=4)
        ball((0,0,.184),(.151,.151,.249),'coral',16,9)
        ring((0,0,.081),.173,.012,'chased','xy',20,6)
        lathe((0,0,.385),[(0,.073),(.057,.094),(.098,.043),(.224,.003)],'chased',12)
def near_flame(c,r,material):
    ball(c,(r*.894,r*.917,r*1.114),material,12,7)

