"""四坡屋面按原来的起翘曲线放样。瓦垄顺坡直落，斜脊截断边垄，构件随檐线转折。"""
from mesh import *
import mesh as core
from math import atan,ceil

def packed(matrix):
    return [round(matrix[i][j],6) for i in range(3) for j in range(4)]
def register(key,transform):
    name=core.mesh.n
    row=core.info.setdefault('eaves',{}).setdefault(name,{'joints':{},'locations':[]})
    frame=T(*(-core.mesh.origin))@core.world@transform
    row['joints'].setdefault(key,[]).append(packed(frame))
def arrange():
    for name,group in core.info.get('eaves',{}).items():
        proto=core.objects[name]
        group['locations']=[packed(o.matrix_world) for o in core.objects.values() if o.data==proto.data]
        assert group['locations']
def cup(p,scale=1.):
    register('Lamp',T(*p)@S(scale))
def burning(p,r,color):
    core.info.setdefault('sconces',[]).append(len(core.points))
    point(p,r,color)
def bracket(x,y,z,r,scale=1.):
    size=clamp(.648+r*1.45,.714,1.183)*scale
    register('Gong',T(x,y,z)@S(size))
def capstrip(a,b,scale):
    # 量取曲面上相邻的两个铰点，把半圆瓦的轴向调整至局部切向。
    delta=b-a
    rot=delta.to_track_quat('Y','Z').to_matrix().to_4x4()
    register('Ridge',T(*a)@rot@S(scale,delta.length,scale))
def roof(x,y,z,w,d,h,detail=1,hip=.38,col='tile',lamplit=True):
    a=w*.5;b=d*.5;f=a*hip
    # 有意留一条暗灰缝。大面使用同一模数，檐头的滴水与仰瓦对齐。
    scale=clamp(.893+.094*(h-1.59),.776,1.112)
    def one(p,q,rr,run):
        def pos(i,v):
            z0=h*(.59*v+.41*v*v+(.245*abs(i)**3.8-.04)*(1-v)**1.55)
            return V((i*mix(p,rr,v),-q+run*v,z0))
        count=max(6,round(2*p/(.278*scale)))
        pitch=2*p/count
        gauge=pitch/.28
        tracks=round(sqrt(run**2+h**2)/(.395*scale))
        tracks=max(4,tracks)
        # 各垄的轮廓由筒瓦拱顶落向仰瓦的弧槽。斜脊边上的短垄单独收头。
        dense=detail>0 or core.mesh.n in ('Gallery','GateOfCourt')
        cross=([(.0,.076),(.146,.063),(.212,.034),(.225,.006),(.312,-.008),(.5,-.022),(.688,-.008),(.775,.006),(.788,.034),(.854,.063)] if dense else [(0,.077),(.195,.047),(.248,.002),(.5,-.02),(.752,.002),(.805,.047)])
        cross=[(j+dx,dz*gauge) for j in range(count) for dx,dz in cross]+[(count,.076*gauge)]
        # 迎光的前三皮瓦另做搭接断面。筒瓦与仰瓦错开，斜脊附近将余量收进灰背。
        courses=min(3 if dense else 2,tracks-1)
        rest=max(4,min(20 if dense else 10,tracks-courses))
        steps=4*courses+rest
        body=[];uv=[]
        for u,dz in cross:
            xx=u*pitch-p
            limit=min(1.,max(0.,(p-abs(xx))/max(.0001,p-rr)))
            broad=abs(u%1-.5)>.281
            shift=.36 if broad else 0
            # 两侧随屋面收窄，包边不越出斜脊。最后一皮接回原有顺坡分缝。
            last=courses-shift+.206
            ease=min(1.,limit*tracks/(last+.48))
            plan=[(0,.001)]
            for skin in range(1,courses+1):
                joint=skin-shift
                for f,lip in ((-.037,-.0018),(.004,.0012),(.048,.0128),(.206,.0103)):
                    plan.append(((joint+f)*ease/tracks,lip*ease))
            outside=plan[-1][0]
            plan.extend((mix(outside,limit,j/rest),.001) for j in range(1,rest+1))
            for v,lip in plan:
                i=clamp(xx/max(.0001,mix(p,rr,v)),-1,1)
                location=pos(i,v)
                location.z+=dz+lip*gauge*(1. if broad else .81)
                body.append(location);uv.append((u,tracks*v))
        base=verts(body)
        for i in range(len(cross)-1):
            for k in range(steps):
                j=i*(steps+1)+k
                ids=(j,j+steps+1,j+steps+2,j+1)
                if i==0:ids=ids[:3]
                if i==len(cross)-2:ids=(ids[0],ids[1],ids[3])
                core.mesh.poly(tuple(base+t for t in ids),'kilnBody',tuple(uv[t] for t in ids),True)
        # 木望板封住瓦槽下的通缝，内侧不露天光。
        n=max(16,round(p/.47))
        grid([[pos(i/n*2-1,v)-V((0,0,.069*scale)) for i in range(n+1)] for v in [0,.17,.4,.63,.82,1]],'beam',uvbox(0,0,p*.68,run*.31),flip=True)
        def e(t):return pos(t*2-1,0)
        def strip(y0,z0,y1,z1,m):
            grid([[e(i/count)+V((0,yy*scale,zz*scale)) for i in range(count+1)] for yy,zz in [(y0,z0),(y1,z1)]],m,uvbox(0,0,p*.54,.243))
        strip(.016,-.304,.016,-.036,'carmine')
        strip(-.06,-.102,-.06,-.019,'kilnBlue')
        strip(-.06,-.019,.014,.022,'kilnBlue')
        strip(-.06,-.104,.03,-.128,'oldgold')
        strip(-.011,-.271,-.011,-.197,'teal')
        strip(.041,-.28,.632,-.224,'carmine')
        # 斜接切口处以抹角梁托住飞子，檐口两面在此相会。
        pa=pos(-1,0)+V((0,0,-.272*scale))
        pb=pos(-1,min(.617,1.826/max(1.,sqrt(run**2+(p-rr)**2))))-V((0,0,.207*scale))
        beam(pa,pb,.191*scale,.17*scale,'carmine')
        rod(pa,pb,.041*scale,'oldgold',8)
        for y1,z1,r,ma in [(-.026,-.133,.024,'oldgold'),(-.018,-.183,.014,'chased'),(-.012,-.254,.019,'oldgold')]:
            tube([e(i/count)+V((0,y1*scale,z1*scale)) for i in range(count+1)],r*scale,ma,7,uvbox(0,0,.27,p*1.1))
        # 端瓦的局部 X 轴平行檐线，角部连续转动。
        for j in range(count):
            p1,p2=e(j/count),e((j+1)/count)
            step=p2-p1
            tilt=atan2(step.z,step.x)
            register('End',T(*p1)@Ry(-tilt)@S(step.length/.28,gauge,gauge))
            if j:
                # 两端的椽轴向屋心收进，和另一坡交会于角梁。中段椽轴彼此平行。
                from_corner=min(j,count-j)
                side=1 if j>count*.5 else -1
                yaw=side*.731*max(0,1.-from_corner/9.)**1.18
                drop=.292*scale
                root=p1+V((-side*.091*abs(sin(yaw)),.062,-drop))
                reach=clamp(.24*q+.156,.785,1.747)
                register('Rafter',T(*root)@Rz(yaw)@Rx(-.39*abs(yaw))@Ry(-tilt*.485)@S(gauge,reach,gauge))
        # 斜脊的底垫与上层相错铺设的脊瓦。
        edge=lambda v:pos(-1,v)
        nhip=max(4,round((edge(0)-edge(1)).length/(.43*scale)))
        path=[edge(j/nhip)+V((0,0,.052*scale)) for j in range(nhip+1)]
        tube(path,.119*scale,'oldgold',8,uvbox(0,0,.912,nhip*.144))
        for p0,p1 in zip(path,path[1:]):capstrip(p0,p1,scale)
        turn=atan2(-p+rr,run)
        register('Chime',T(*edge(0))@Rz(turn)@S(scale*(.814 if not detail else 1)))
        # 灯线与主瓦口错开，光点的位置与数目仍取自原工位。
        if lamplit:
            cnt=int(p*4)
            for i in range(cnt+1):
                pt=e(i/cnt)
                pt+=V((0,-.203,-.151))
                cup(pt,1 if detail else .773)
                burning(pt,.074 if detail else .05,0 if i%4 else 1)
            if detail:
                for i in range(1,8):
                    core.info.setdefault('crestFlames',[]).append(len(core.points))
                    tip=edge(i/7)+V((0,-.042,.263))
                    rod(tip-V((0,0,.136)),tip-V((0,0,.033)),.033,'oldgold',13,.068)
                    ring(tip-V((0,0,.031)),.067,.006,'chased','xy',17,6)
                    rod(tip-V((0,0,.043)),tip-V((0,0,.018)),.009,'charcoal',8)
                    point(tip,.075,1)
    with at(T(x,y,z)):
        info=core.info.setdefault('roofs',[])
        info.append(dict(part=core.mesh.n,origin=webloc((0,0,0)),size=[round(r,5) for r in (w,d,h)],hip=hip,light=lamplit))
        for side in (0,1):
            with at(Rz(side*pi)):
                one(a,b,f,b)
            with at(Rz(side*pi+pi/2)):
                one(b,a,0,a-f)
        box((0,0,-.162),(w*.756,d*.73,max(.15,h*.11)),'beam')
        if f>.01:
            for z0,r,ma in [(.0,.149,'kilnJade'),(.175,.089,'oldgold'),(.244,.042,'chased')]:
                rod((-f,0,h+z0*scale),(f,0,h+z0*scale),r*scale,ma,12)
            for j in [-1,1]:
                register('Kiss',T(f*j,0,h+.034)@Rz(pi if j<0 else 0)@S(scale*(.791 if not detail else 1)))
            n=max(1,round(2*f/(.444*scale)))
            for i in range(1,n):
                with at(T(-f+2*f*i/n,0,h)@Ry(pi/2)):
                    ring((0,0,0),.151*scale,.014,'chased','xy',15,5)
        else:
            register('Crown',T(0,0,h)@S(scale))
