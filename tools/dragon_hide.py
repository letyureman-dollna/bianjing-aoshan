"""沿原灯龙中心线覆鳞，脊背、腹甲、竹篾和灯托各有截面。
每组鳞片与灯盏共享弧长参数，弯颈使用连续插值的法向。"""
from dragon_ridges import *
from bisect import bisect_right

class Brocade:
    def __init__(self,s,path,width):
        self.s=s;self.name='L' if s<0 else 'R'
        self.path=path;self.n=len(path)-1
        self.tangent=[unit(path[min(i+1,self.n)]-path[max(i-1,0)]) for i in range(self.n+1)]
        self.width=width
        # 积分段长除以局部半径，逐渐缩小尾部的覆鳞尺寸。
        self.dist=[0.]
        for i,p in enumerate(path[:-1]):
            r=max(.312,width((i+.5)/self.n))
            self.dist.append(self.dist[-1]+(path[i+1]-p).length/r)
        self.rows=round(self.dist[-1]/.449)
        self.pitch=self.dist[-1]/self.rows
        core.info.setdefault('dragons',{})[self.name]={'rows':self.rows,'paws':4,'digits':16,'tail':9,'antlers':2}
        self.cols=20
        self.step=tau/self.cols
    def t(self,f):
        u=clamp(f*self.pitch,0,self.dist[-1])
        k=min(self.n-1,max(0,bisect_right(self.dist,u)-1))
        return (k+(u-self.dist[k])/(self.dist[k+1]-self.dist[k]))/self.n
    def frame(self,t):
        off=self.n*clamp(t)
        j=min(self.n-1,int(off));f=off-j
        p=self.path[j].lerp(self.path[j+1],f)
        d=self.tangent[j].lerp(self.tangent[j+1],f).normalized()
        z=unit(V((0,-1,0)).cross(d))*self.s
        front=d.cross(z)*self.s
        return p,d,z,front
    def ring(self,f):
        t=self.t(f)
        c,d,z,v=self.frame(t);r=self.width(t)
        # 把较粗的缠线藏在鳞片下，端部随绑扎逐渐收细。
        return c,r*z,r*v
    def pos(self,f,a,h=1.):
        c,z,v=self.ring(f)
        return c+h*(sin(a)*z+cos(a)*v)
    def twist(self,i):
        return .077*sin(i*.104)+.023*sin(i*.419)
    def scales(self):
        base=[]
        n=self.rows
        for j in range(2*n+1):
            c,z,v=self.ring(j*.5)
            base.append([c+.968*(v*cos(a*tau/42)+z*sin(a*tau/42)) for a in range(42)])
        shell(base,SEA if self.s<0 else JADE,flip=self.s>0,uv=uvbox(0,0,4,48))
        count=0
        for i in range(n-1):
            # 鳞片的金缘略向外翻，内侧露出青底。隔行错开半片。
            detail=self.t(i)<.901
            nu,nv=(10,5) if detail else (6,3)
            source=[]
            for t in samples(nv):
                row=[]
                for u in samples(nu):
                    x=2*u-1
                    f=i+1.384*t-.56*t*abs(x)**1.931+.114*x*x-.209
                    h=.986+.039*t+.036*sin(pi*t)*(1-x*x)+.016*t*(1-x*x)
                    rib=.0021*sin(pi*t)*cos(4*x*pi)
                    row.append((self.ring(f),self.step*x*(.599+.108*sin(pi*t)),h+rib))
                source.append(row)
            for j in range(-1,self.cols-4):
                theta=-.975+self.step*(j+.5*(i%2))+self.twist(i)
                if theta<-1.098 or theta>4.232:continue
                rows=[]
                for part in source:
                    rr=[]
                    for (c,z,v),a,w in part:
                        u=theta+a
                        rr.append(c+w*(z*sin(u)+v*cos(u)))
                    rows.append(rr)
                kind=int((i+2*j+(1 if self.s>0 else 0))%4==0)
                if self.s>0:kind=1-kind
                grid(rows,TILE,medallion(kind),flip=self.s>0)
                if cos(theta)>.081 and detail:
                    # 正面再包一道立起的金属缘，背面用同一幅描金绢画收边。
                    lip=[vtx+unit(vtx-source[-1][k][0][0])*(.0131*self.width(self.t(i))) for k,vtx in enumerate(rows[-1])]
                    grid([rows[-1],lip],FOIL,flip=self.s<0)
                count+=1
        core.info['dragons'][self.name]['scales']=count
        print('DRAGON SCALES',self.name,count,'rows',n,flush=True)
    def plates(self):
        # 腹部横甲与两边的红底金箍。
        n=self.rows
        for j in range(n-1):
            unitr=self.width(self.t(j));bands=[]
            for v in samples(4):
                row=[]
                for u in samples(10):
                    a=2*u-1
                    k=j+1.162*v-.17+.262*(1.-a*a)
                    w=1.003+.034*v+.038*sin(pi*v)**.63
                    row.append(self.pos(k,-pi/2+.623*a+self.twist(j),w))
                bands.append(row)
            shellColor=FOIL if j%3==0 else HORN
            grid(bands,shellColor,flip=self.s>0)
            if j%2==0:edge(bands[-1],.0094*unitr,RUST,4)
        for side in (-1,1):
            for off,w,ma in ((0,.041,RUST),(.048,.022,HORN),(-.047,.024,FOIL)):
                points=[self.pos(j/2,-pi/2+side*(.587+off)+self.twist(j/2),1.048) for j in range(n*2)]
                tube(points,lambda t:w*self.width(self.t(t*n)),ma,8)
    def dorsal(self):
        n=self.rows
        for x in (-1,1):
            for k in [0,1]:
                ps=[self.pos(j*.5,pi/2+x*(.153+.069*k)+self.twist(j*.5),1.029) for j in range(n*2)]
                tube(ps,lambda t:(.034 if k else .052)*self.width(self.t(t*n)),RED if k else FOIL,7)
        # 交替的卷焰沿脊起伏。贴金面朝外，背面保留可辨识的深红色。
        for i in range(1,n-1,2):
            t=self.t(i)
            c,d,z,f=self.frame(t)
            r=self.width(t)
            v=z*cos(self.twist(i))-f*sin(self.twist(i))
            l=r*(.64+.292*sin(i*1.227)**2+.096*cos(i*.194))
            p=c+v*r*.943
            path=[p,p+v*(.38*l)+d*.113*r,
              p+v*(.657*l)+d*.429*r+f*.054*r,p+v*(.746*l)+d*.748*r+f*.079*r,
              p+v*l+d*.891*r,p+v*l*1.075+d*r*.919-f*r*.066]
            ripple(path,.18*r,FIN if i%4==1 else FOIL,f,.503,HORN,i,True,4)
            plume([p+d*r*.26,p+d*r*.417+v*.296*l,p+d*.74*r+v*.409*l,p+d*.987*r+v*.566*l],
                   r*.097,JADE if i%4==1 else RED,f,FOIL,3)
    def tail(self):
        p0=self.path[-6]
        p,d,z,f=self.frame(.984)
        r=self.width(.971)
        for j in range(-4,5):
            k=j/4
            side=1 if k>0 else -1
            m=(1.-.416*k*k)*(.897+.217*cos(3*pi*k))
            ray=unit(d+.962*z*k+.165*f*cos(11*k))
            chain=[p0,p+z*.211*k,p+.441*ray+z*.194*k,
               p+.919*m*ray+z*(.277+.188*k)+f*.164,
               p+1.516*m*ray+z*(.361*k+.161)+f*.281,
               p+2.156*m*ray+z*(.38*k-.141)+f*(.154*k),
               p+2.753*m*ray+z*(.562*k+.112)+f*(.193*k)]
            color=[FOIL,FIN,SEA,HORN,FIN,FOIL,RED,JADE,FIN][j+4]
            ripple(chain,.177+.084*(1.-k*k),color,f,.671,HORN,j,False,10)
            for q in [-1,1]:
                out=[v+z*(q*.104*(.3+t))+f*.122 for v,t in zip(chain,samples(6))]
                shoot(out,.012,'chased',5,5)
        for i in range(6):
            u=.976-.00224*i
            c,a,_,_=self.frame(u)
            torque(c,a,self.width(u)*1.049,FOIL if i%2 else RED,26,.021)
    def armature(self,frame):
        # 随原图的支点，补上固定龙筒的草束、竹篾和双绞绳。
        for i in [11,23,39,56,80,94,114,133,154,163]:
            t=i/len(self.path)
            c,d,z,f=frame(t)
            p=c+V((0,.745,0))
            q=V((clamp(p.x,-24.66,24.66),1.546,max(7,p.z-2.716)))
            beam(c,q,.133,.171,'bamboo')
            rod(q,V((q.x,q.y,6.5)),.108,'cedar',7)
            top=V((q.x,2.812,q.z+1.91))
            rod(c+V((0,.477,0)),top,.052,'oldgold',6)
            rod(q,top,.074,'cedar',8)
            rod(top,top+V((0,0,-1.91)),.067,'bamboo',8)
            beam(q,top+V((0,0,-1.91)),.129,.127,'cedar')
            for p0 in (q,top):
                ball(p0,.128,'brassShadow',10,6)
            r=self.width(t)
            join=c.lerp(q,.314)
            for side in (-1,1):
                sidePoint=c+.416*r*side*d-.823*r*f
                rod(sidePoint,join,.043,'bamboo',7)
                rod(sidePoint,c+.442*r*side*d-r*.583*f,.042,'chased',8)
            for k in range(11):
                a=2.61+(k-5)*.095
                root=c+.927*r*(f*cos(a)+z*sin(a))
                path=[root-d*.881*r,root+.032*z,root+.086*f+d*.841*r,root+d*.979*r-.066*f]
                shoot(path,.028*r,'straw' if k%2 else 'bamboo',5,3,.329)
            for n in range(5):
                at=join+unit(q-c)*.036*(n-2)
                torque(at,q-c,.136+.024*sin(n),FOIL if n==2 else 'twine',19,.019)
            for k in range(2):
                path=[c+r*(1.032*(f*cos(a)+z*sin(a))+d*(.039*cos(a*25)*(-1 if k else 1))) for a in np.linspace(1.83,5.258,59)]
                edge(path,r*.021,'bamboo' if not k else 'straw',5)
    def build(self,frame):
        with batch('Dragon_'+self.name):self.scales();self.plates()
        with batch('DragonCrest_'+self.name):self.dorsal();self.tail()
        with batch('DragonFrame_'+self.name):self.armature(frame)
        from dragon_claws import talons
        with batch('DragonPaws_'+self.name):talons(self)

