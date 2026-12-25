"""灯彩和人物。Mesh 与灯芯分开，动态实现在同名局部轴上。"""
from architecture import *
from math import exp
def tassel(c,w,h,ma='silk',rich=False):
    with at(T(*c)):
        lathe((0,0,0),[(-h,w*1.1),(-h*.7,w*.88),(-h*.31,w*.56),(-h*.26,w*.58),(-h*.14,w*.38),(0,.001)],ma,8)
        rod((0,0,-h*.31),(0,0,-h*.22),w*.63,'gold',9)
        ball((0,0,-h*.12),w*.69,'oldgold',8,4)
        if rich:
            for i in range(10):
                a=i*tau/10
                rod((w*cos(a)*.48,w*sin(a)*.48,-h*.36),(w*1.13*cos(a),w*1.13*sin(a),-h*rand(.9,1.04)),.009,'ginger',4)
def kit_lamp(style,kind,level):
    from lantern_joinery import make
    make(style,kind,level)
def garment():
    return choice(['robes','moss','silk','claret','smalt','plum','peach','linen','bottle','indigo'])
import carved_people as cast
def person(variant=0,detail=True,rich=False,marionette=False):
    cast.street(variant,detail,marionette)
def prototypes():
    from eave_fittings import build as eaves
    eaves()
    for style in range(3):
        for kind in range(3):
            with batch('Lantern_%d_%d_0'%(style,kind)):
                kit_lamp(style,kind,0)
        for level in (1,2,3):
            with batch('Lantern_%d_0_%d'%(style,level)):
                kit_lamp(style,0,level)
    # 访客的步态独立于本次使用的灯种总数。
    for _ in range(170):random.random()
    from lantern_joinery import make
    for style in range(3):
        for level in range(4):
            with batch('Seat_%d_0_%d'%(style,level)):
                make(style,0,level,True)
    seed=random.getstate()
    for i in range(12):
        with batch('Visitor_%02d'%i):person(i,True)
    # 远版共用足位和头部转角，换景不改姿势。
    random.setstate(seed)
    for i in range(12):
        with batch('FarVisitor_%02d'%i):person(i,False)
def join_crowd(x,y,z=0,scale=1,turn=pi,v=None,hand=False):
    if v==None:v=randint(0,11)
    core.info.setdefault('visitors',[]).append(webloc((x,y,z))+[round(scale,3),round(turn,3),v])
    if hand:
        with at(T(x,y,z)@Rz(turn)@S(scale)):
            hand=(.321,-.318,1.189) if v%3==0 else (.217,-.191,1.005) if v%5==1 else (.061,-.305,1.075)
            rod(hand,(.48,-.47,1.6),.016,'bamboo',5)
            key=choice([0,1,2])
            rod((.48,-.47,1.6),(.711,-.53,1.683),.014,'bamboo',7)
            fitting.join((.711,-.53,1.34),.165,key,(.711,-.53,1.683))
            lamp((.711,-.53,1.34),.165,key,choice([0,1,2]))
def relief(x,y,z,r,paint=2):
    with at(T(x,y,z)):
        for i,(m,width) in enumerate([('lacquer',.09),('gold',.055),('gilt',.023)]):
            ring((0,-.015*i,0),r*(1-.036*i),r*width,m,'xz',40,6)
        rows=[]
        for j in range(12):
            v=pi*(j/11-.5)
            rows.append([((i/20*2-1)*cos(v)*r,-.07*r,r*sin(v)) for i in range(21)])
        f=medallion(paint)
        grid(rows,'fresco',lambda u,v:f((u-.5)*cos(pi*(v-.5))+.5,.5+.5*sin(pi*(v-.5))))
