"""龙角用连续曲面融合枝杈，髯须由骨线、侧锋和长丝构成。"""
from dragon_ridges import *
def horn(d,s):
    K=d*s
    base=reflected([(.522,.186,.91),(.63,.277,1.349),(.695,.52,1.614),(.716,.916,1.883),(.862,1.361,2.022),(.988,1.726,2.28),(1.024,1.931,2.544),(1.018,2.046,2.772+.074*K)],d)
    branches=[[(.656,.452,1.592),(.667,.331,1.891),(.627,.176,2.128),(.666,.228,2.381)],
              [(.741,.976,1.893),(.996,.982,2.204),(1.113,1.153,2.406),(1.132,1.16,2.662)],
              [(.86,1.417,2.075),(.768,1.67,2.246),(.651,1.784,2.413),(.633,1.931,2.51)]]
    clay=Clay(.0169)
    tracks=[]
    for i,pts in enumerate([base]+[reflected(p,d) for p in branches]):
        path=curve(pts,6)
        def radius(t):return (.209 if not i else .105 if i==1 else .096)*(.063+(1-t)**.631*(1+.051*sin(17.64*t)))
        clay.chain(path,radius,lambda t:.063-.045*t,2)
        tracks.append((path,[radius(f) for f in samples(len(path)-1)]))
    shell=ChasedSurface(clay,'dragonAntler',3)
    path,radii=tracks[0]
    # 角根沿真实角面贴合五道箍，绞丝与嵌珠缠绕在最宽的两道箍间。
    for k,col,size in [(3,FOIL,.024),(4,'leaf',.014),(6,SEA,.041),(7,RUST,.014),(8,FOIL,.026),(9,'leaf',.012)]:
        c=path[k]
        shell.bezel(c,path[k+1]-path[k-1],size,col,44,.006)
    a=unit(path[7]-path[5]);u=unit(a.cross(V((d,0,0))));v=a.cross(u)
    for j in range(14):
        phi=tau*j/14
        ray=u*cos(phi)+v*sin(phi)
        pt=shell.reach(path[6],ray,.035)
        with at(T(*pt)@V((0,-1,0)).rotation_difference(ray).to_matrix().to_4x4()):
            cabochon((0,0,0),.033,.04,'coral' if j%2 else 'kingfisher','chased',12)
    for i,(p,r) in enumerate(tracks):
        count=11 if i==0 else 6
        for m in range(count):
            # 刻纹分段止于枝杈两侧，跨越分叉的部分重新贴到合并后的角面上。
            sections=[[]]
            for t in samples((len(p)-1)*3):
                f=mix(.226 if not i else .118,.974,t)*(len(p)-1)
                j=int(f);c=p[j].lerp(p[j+1],f-j)
                q=p[j+1]-p[max(0,j-1)]
                q1=p[min(len(p)-1,j+2)]-p[j]
                a=unit(q.lerp(q1,f-j))
                u=unit(a.cross(V((d,0,.072))));v=u.cross(a)
                angle=m*tau/count+.221*sin(8.64*t+m*.63)+.069*sin(t*24+m)
                ray=u*cos(angle)+v*sin(angle)
                P=shell.reach(c,ray,.0029)
                if (P-c).length>mix(r[j],r[j+1],f-j)*1.36+.012:
                    if sections[-1]:sections.append([])
                else:sections[-1].append(P)
            for points in sections:
                if len(points)<6:continue
                taper(points,(.0062 if i==0 else .0045)*(1 if m%2==0 else .825),FOIL if m%3==0 else 'leaf' if m%3==1 else 'chased',6,1)
    # 耳廓从角根侧后伸出，廓线、内褶和反折的尖部一同放样。
    bands=[]
    for t in samples(17):
        p=bylen(reflected([(.741,.006,.59),(1.128,.084,.881),(1.397,.317,1.134),(1.57,.755,1.282),(1.678,.868,1.44)],d),t)
        w=.036*(1-t)+.296*sin(pi*t)**.746
        row=[]
        for f in samples(10):
            u=2*f-1
            row.append(p+w*V((.448*d*u,-.713*u*u+.153*u,-.921*u)))
        bands.append(row)
    grid(bands,RED,flip=d<0)
    back=[[p+V((-.027*d,.054,-.016)) for p in row] for row in bands]
    grid(back,SEA,flip=d>0)
    for j in (0,-1,5):
        edge([row[j] for row in bands],lambda t:(.021 if j==5 else .049)*(.063+sin(pi*t)**.527),FOIL if j!=5 else HORN,7)
    for j in range(1,6):
        arc=[bands[3+j][4],bands[3+j][6],bands[4+j][8],bands[6+j][10]]
        taper(arc,.021,'chased',6,4)

def side_mane(d,s):
    # 鬓鬣从颧下绕至颈背，两龙各有不同的叠色和卷曲角度。
    for tier in (0,1):
        for i in range(10 if not tier else 7):
            t=(i+.298*tier)/(9 if not tier else 6.6)
            a=mix(1.345,-1.063,t)
            p=V((.831*d*cos(a),.116+.624*tier+.141*t,.214+.903*sin(a)))
            v=V((d*cos(a),0,sin(a)))
            w=V((-sin(a)*d,0,cos(a)))
            b=V((0,1,0))
            amp=.122*sin(6.6*t+1.322*d+s*2.3)
            u=1.03+.22*sin(12.94*t+s*2.462)*cos(5*t+d)
            points=[p,p+v*.329+b*.282,p+v*(.572+.147*tier)+b*.593+w*.146,
                    p+v*(.656+amp)+b*1.079+w*(.129+amp),p+v*(.543+amp)+b*1.473+w*.051,
                    p+v*(.609+amp)+b*(1.944*u)+w*.112,p+v*(1+amp)+b*(2.407*u)+w*(.19+.236*amp)]
            color=(FIN,FOIL,SEA,RED,HORN)[(i+2*tier+(s>0))%5]
            ripple(points,.214+.062*tier,color,v,.523,HORN if color!=FOIL else 'leaf',i+tier,bool(tier),6)
            if i%2==0:
                shoot([q+w*.146+v*.093 for q in points[1:]],.047,HORN,7,5)
    for i in range(4):
        t=i/3
        p=reflected([(.732,-.596,-.143),(.997,-.511,-.389),(1.141+.127*t,-.197,-.467-.238*t),
          (1.342+.071*t,.246,-.402-.412*t),(1.598,.529,-.488-.433*t),
          (1.776+.031*t,.961,-.442-.429*t),(1.971,.994,-.246-.517*t)],d)
        ripple(p,.122,[FOIL,FIN,RED,HORN][i],(d,-.62,-.438),.543,'leaf',i,True,4)

def whiskers(d,s):
    # 鼻侧的长须向两翼挑出，回转从颊外过，不挡瞳面。
    pts=reflected([(.483,-2.321,.327),(.773,-2.407,.239),(1.066,-2.37,-.086),
      (1.418,-2.239,-.169),(1.873,-2.107,.009),(2.354,-1.784,.282+.116*s*d),
      (2.559,-1.329,.744),(2.473,-.831,1.201),(2.536,-.342,1.643+.191*d*s),
      (2.908,-.176,1.848),(3.327,-.288,1.884),(3.558,-.327,2.219+.27*d*s)],d)
    path=curve(pts,8)
    for j in (-1,0,1):
        line=[p+V((.014*d*j,-.041*abs(j),j*(.028+.121*t**3)*cos(4.313*t))) for p,t in zip(path,samples(len(path)-1))]
        shoot(line,.059 if not j else .0135,FOIL if not j else 'leaf',11 if not j else 5,1,.012,.093)
    for k in (5,8,10):
        torque(path[k],path[k+1]-path[k-1],.062,JADE if k==8 else 'leaf',14,.009)
    long=reflected([(.441,-1.837,.161),(.78,-1.441,-.091),(1.144,-1.068,-.501),(1.557,-.672,-.634),
        (1.734,-.291,-.938),(1.819,-.027,-1.323),(2.119,.456,-1.456),(2.563,.866,-1.31),(2.785,1.381,-.966)],d)
    ripple(long,.071,HORN,(d,-.3,.341),.647,FOIL,1,True,7)
    for k in (0,1):
        points=[p+V((.012*d*k,.014,.067-.134*k)) for p in long]
        shoot(points,.014,'leaf',6,5)
    # 两束须各穿入吻上的金扣。
    for root in ((.646,-2.385,.28),(.603,-1.633,.036)):
        with at(T(d*root[0],*root[1:])@Rz(d*1.228)):
            cabochon((0,0,0),.104,.102,'kingfisher','chased',16)
    for k in range(6):
        a=tau*k/6
        off=V((d*.019,-.092*cos(a),.092*sin(a)))
        ball(pts[0]+off+V((d*.166,-.043,-.049)),(.036,.039,.038),FOIL if k%2 else BEAD,10,6)

def beard(s):
    for j in range(-7,8):
        t=j/7
        sign=-1 if j<0 else 1
        h=abs(t)
        l=(.99-.379*h**1.645)*(.979+.096*cos(18*t))
        x=t*.409;y=-2.166+.272*h*h
        cu=.163*sin(t*7.12+1.613*s)
        p=[(x,y,-.941),(t*.461,y-.038,-1.177),(t*.496+cu*.233,y+.169,-1.134-.349*l),
           (t*.716+cu*.615,y+.489,-1.127-.688*l),(t*.768+cu,y+.607,-1.194-.913*l),
           (.864*t-.261*cu,y+.554,-1.157-1.139*l),(.94*t-.758*cu,y+.733,-1.123-1.357*l)]
        color=(HORN,FOIL,FIN,FOIL,HORN,FOIL)[(j+9)%6]
        ripple(p,.096+.022*cos(22*t),color,(.426*t,-.947,-.226),.831,'leaf',j,j%3!=0,7)
        for side in (-1,1):
            q=[V(r)+V((.039*side,-.043,.048*sin(.9*k+.3*t))) for k,r in enumerate(p)]
            shoot(q,.009 if j%2 else .013,'chased' if side<0 else HORN,6,6)
    for d in (-1,1):
        p=reflected([(.111,-2.411,-.738),(.301,-2.346,-.781),(.443,-2.162,-.856),(.553,-1.883,-.866),(.628,-1.517,-.747),(.701,-1.174,-.663)],d)
        ripple(p,.101,FOIL,(d,-.564,-.184),.58,HORN,1,True)
    cabochon((0,-2.42,-.793),.103,.087,'kingfisher','chased',15)

def crest(s):
    for d in (-1,1):
        horn(d,s)
        side_mane(d,s)
        whiskers(d,s)
    beard(s)
    for i in range(5):
        y=-.705+i*.427
        z=1.173-.146*(i-2)**2*.38
        p=[(0,y,z),(0,y+.083,z+.266),(.041*s,y+.376,z+.473),(.043*s,y+.672,z+.513),(-.037*s,y+.853,z+.741)]
        ripple(p,.164,FIN if i%2==1 else FOIL,(-1,0,.05),.603,HORN,i,False,5)
