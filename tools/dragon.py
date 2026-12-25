"""北宋草龙。灯芯沿龙身的曲线截面排布，首尾的外形与色彩均为设计推演。"""
from figures import *
def flame(ps,w,ma='gilt',steps=4):
    path=curve(ps,steps)
    tube(path,lambda t:max(.002,w*(1-t)**.73*(.84+.27*sin(tau*t))),ma,7)
def head(s=-1):
    from dragon_mask import mask
    mask(s)

def dragon(s):
    axis=[(6.61,-6.96,18.9),(9.4,-5.48,18.26),(13.5,-4.11,15.25),(17.8,-3.89,16.33),(21.71,-3.51,18.61),(24.81,-3.71,17.78),(25.7,-4.59,14.994),(23.41,-5.31,12.58),(19.29,-5.88,12.4),(17.05,-5.642,10.96),(19.112,-5.002,9.46),(23.035,-4.37,10.09),(26.3,-4.16,11.63),(28.82,-4.109,11.68),(30.57,-4.52,13.95)]
    path=curve([(a*s,b,c) for a,b,c in axis],12)
    def width(t):return .026+1.14*(1-t)**.55*(1+.057*cos(t*tau*2))
    def frame(t):
        k=clamp(t)*(len(path)-1)
        j=min(int(k),len(path)-2)
        c=path[j].lerp(path[j+1],k-j)
        v=(path[min(j+2,len(path)-1)]-path[max(j-1,0)]).normalized()
        z=V((0,-1,0)).cross(v).normalized()*s; front=v.cross(z)*s
        return c,v,z,front
    from dragon_hide import Brocade
    cloth=Brocade(s,path,width)
    cloth.build(frame)
    with batch('Head_L' if s<0 else 'Head_R'):
        with at(T(*path[0])@Rz(-s*1.033)@Rx(-.08)@S(1.25)):
            head(s)
    from dragon_holders import Lamplighter
    Lamplighter(cloth).arrange()
    for k in (1,3,5,8,11):light((axis[k][0]*s,axis[k][1]-2.1,axis[k][2]+.3),0,374,2.1,False)
    light((s*6.88,-10,19.67),1,418,2.38)

