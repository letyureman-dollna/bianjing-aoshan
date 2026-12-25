"""三维街市环境，灯山以北设御街，数字模型压缩街道纵深。"""
from figures import *
from eaves import cup,burning
def gallery():
    joinery.street_eaves()
    box((0,0,.47),(13.9,5.6,.94),'stone')
    for i in range(2):
        z=i*4.15+.88
        with at(T(0,0,z)):
            box((0,.6,1.62),(13.45,4.68,3.4),'clay')
            screen(0,-1.89,.04,13.2,3.21,16,'window',False)
            box((0,0,3.23),(13.9,5.4,.29),'oldgold')
            box((0,0,3.48),(13.95,5.5,.21),'vermilion')
            for x in [-6.7,-3.35,0,3.35,6.7]:
                pillar(x,-2.67,0,3.37,.17,False)
                bracket(x,-2.808,3.36,.17)
            if i:
                box((0,0,0),(13.93,6.6,.29),'carmine')
                rail((-6.8,-3.23,.18),(6.8,-3.23,.18),.87,1.34,False)
            roof(0,0,3.77,14.6,7.6,1.43 if i==0 else 2.3,0,.55,lamplit=False)
    for j in range(31):
        for h in [4.48,8.66]:cup(((j-15)*.44,-3.991,h))
    for j in range(9):
        x=(j-4)*1.53
        fitting.join((x,-4,3.64 if j%2 else 3.47),.44,j%2,(x,-3.814,4.52))
        fitting.join((x,-3.82,7.78),.29,0,(x,-3.82,8.741))
def street():
    core.new_collection('02 | 两廊与市集')
    with batch('Gallery'):gallery()
    core.objects['Gallery'].matrix_world=T(33,-54,0)@Rz(-pi*.5)
    for s in (1,-1):
        for i in range(-3,7):
            y=-54+14*i
            tr=T(33*s,y,0)@Rz(-s*pi*.5)
            if i!=0 or s<0:reuse('Gallery',tr)
            with at(tr):
                for j in range(9):
                    x=(j-4)*1.53
                    lamp((x,-4,3.64 if j%2 else 3.47),.44,j%2,(j+i)%3)
                    lamp((x,-3.82,7.78),.29,0,j%2)
                for k in range(31):
                    burning(((k-15)*.44,-3.991,4.48),.079,0)
                    burning(((k-15)*.44,-3.991,8.66),.078,1)
                light((0,-4.6,4.1),0,810,4.,False)
    with batch('Arcade'):
        for s in (-1,1):
            for j in range(-4,8):
                y=-59+j*10; x=s*23
                stand_lamp(x,y,4.2,.61)
                if j<7:
                    hanging((x,y,3.989),(x,y+10,3.989),.331,6,.31,-1)
                joinery.veranda_post(s,y)
                for z in [6.4,9.8]:
                    hanging((x+s*1.1,y,z),(x+s*1.1,y+10,z),1.25,6,.46,-1,-1)
                    hanging((x+s*1.1,y,z),(s*29,y+4.7,z-.5),.74,4,.29,0)
                    pointOnWall=(s*29,y+4.7,z-.5)
                    rod(pointOnWall,(s*30.92,y+4.7,z-.5),.042,'brassShadow',12)
                    rod(pointOnWall,(s*30.66,y+4.7,z-1.215),.033,'oldgold',10)
                    ring(pointOnWall,.062,.012,'chased','yz',20,6)
                for k in range(16):point((x+s*1.16,y+k*.62,8.62+1.1*abs(k/8-1)**2),.082,1)
            joinery.veranda_post(s,21)
            for y in [-42,-32,-22,-12,-2]:
                stand_lamp(s*(10-y*.123),y,2.8,.34)
    with batch('GateOfCourt'):
        with at(T(0,-112,0)@Rz(pi)):
            box((0,0,3.1),(145,12,6.2),'clay')
            box((0,0,6.35),(146.2,13,.3),'oldgold')
            pavilion(0,0,6.6,34,11,5.85,1,0,.45)
            for i in (-1,1):pavilion(i*39.5,0,6.64,10,9,4.7,1,0)
    core.new_collection('03 | 远景屋脊')
    with at(T(0,58,.08)):
        with batch('DistantCourt'):
            box((0,0,2.7),(18.15,8,5.42),'earth')
            box((0,0,5.32),(18.2,8.24,.31),'oldgold')
            roof(0,0,5.84,19.7,10.7,3,0,.53,lamplit=False)
    for i in range(60):
        a=(i+rand(-.4,.4))*tau/60; r=rand(65,109)
        x=sin(a)*r;y=cos(a)*r
        if abs(x)<40 and y<0:continue
        reuse('DistantCourt',T(x,y,-.5)@Rz(-a)@S(rand(.9,1.5),1,rand(.7,1.8)))
        for j in range(20):point((x+j-10,y-4,rand(4,6)),rand(.07,.18),j%3)
    with batch('RearCourt'):
        # 视点绕至背面时，补出木山以南的街巷层次。
        for j in range(-4,5):
            h=3.8+1.237*abs(cos(j*2.1))
            x=j*9.33;y=41.25+5.127*cos(j*.794)
            pavilion(x,y,.03,8.64,6.38,h,1+j%2,0,.46,True,False)
            hanging((x-4.66,y-4.711,4.94),(x+4.66,y-4.711,4.94),.8,7,.31,-1,-1)
        for j in range(6):
            t=(j-2.5)*4.3
            stand_lamp(t,28.132,3.81,.342)
            if j<5:hanging((t,28.132,3.636),(t+4.30,28.132,3.636),.299,4,.186,-1)
    # 远城佛塔与重楼避免平直的地平线
    for s in (-1,1):
        with batch('Skyline'+str(s)):
            for x,y,z,n in [(s*42,11,6,3),(s*31,31,3,2),(s*48,-39,4,2),(s*78,-78,6,3)]:
                box((x,y,z/2),(14,12,z),'earth')
                pavilion(x,y,z,11.5,9.5,5.9,n,0,.27)
    core.new_collection('04 | 游人')
    with batch('Procession'):
        claimed=[]
        for j in range(312):
            y=rand(-55,-10);side=choice([-1,1]);x=side*rand(5.8-0.039*y,24.6)
            if y>-18 and abs(x)<12:continue
            if min(abs(x-23),abs(x+23))<.55:continue
            if min([9]+[(x-xx)**2+(y-yy)**2 for xx,yy in claimed])<.41:continue
            if abs(abs(x)-(10-y*.123))<.6 and abs((y+2+5)%10-5)<.69:continue
            if abs(y+15)<1.66 and abs(x)>21.3:continue
            if 18<-y<39 and abs(abs(x)-(10.7+.111*(-y-18)))<.67:continue
            claimed.append((x,y))
            join_crowd(x,y,0,rand(.77,1.11),pi+rand(-.9,.9),hand=rnd()<.235)
        for j in range(17):
            x=choice([-1,1])*rand(2.9,6.1);y=rand(-47,-20)
            join_crowd(x,y,0,rand(.77,1.11),pi+rand(-.51,.51),hand=rnd()<.32)
    core.info['type']='street'

