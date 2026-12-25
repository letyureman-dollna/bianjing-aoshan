"""青狮与白象的鞍鞯。锦地、缘边、花钿与流苏分工序建模。"""
from icon_forms import *
def saddle(lion):
    z=2.872 if lion else 3.021
    width=1.339 if lion else 1.142
    for side in (-1,1):
        def shape(u,v):
            bias=.083*cos(tau*5*u+.33)+.014*cos(tau*12*u)
            disp=width+.043*(.55+cos(tau*7*u))+.013*cos(tau*13*u+7*v)
            x=side*(disp-.738*clamp((v-.626)/.374)**1.431)
            return V((x,-.815+2.26*u+.037*v,1.131+(z-1.13)*v+(1-v)*bias))
        base=[[shape(t,v) for t in samples(74)] for v in samples(26)]
        grid(base,'brocade',medallion(3),flip=side<0)
        for v in (0,.061,.177,.916):
            tube([shape(t,v) for t in samples(72)],.017 if v else .026,'chased',6)
        for u in (0,.035,.965,1):
            tube([shape(u,t) for t in samples(28)],.018,'chased',6)
        grid([[shape(u,v)+V((side*.013,0,0)) for u in samples(72)] for v in np.linspace(.061,.178,6)],'kasaya',repp(3 if lion else 0,3,.079,.231),flip=side<0)
        for j in range(15):
            p=shape((j+.5)/15,0)
            with at(T(*p)@Rz(pi/2*side)@Ry(.094*cos(j*4.77))):
                h=.244+.133*(1+sin(tau*(j+1)/5))*.5
                ring((0,0,-.047),.044,.011,'chased','xz',14,5)
                ball((0,0,-.084),.032,'coral' if j%2 else 'kingfisher',9,6)
                lathe((0,0,-.115),[(-.047,.046),(-.034,.056),(-.006,.027),(.005,.018)],'chased',11)
                for t in [k/9 for k in range(9)]:
                    x,y=cos(t*tau),sin(t*tau)
                    path=[(.026*x,.026*y,-.151),(.038*x,.03*y,-.212),(.059*x+.027,.051*y,-h-.104+.026*cos(t*pi*4))]
                    tube(curve(path,3),.0125,('silk' if j%2 else 'teal') if t>.12 else 'chased',5)
        med=shape(.514,.511)
        with at(T(*med)@Rz(side*pi/2)):
            ball((0,-.023,0),(.34,.083,.34),'chased',29,12)
            ball((0,-.072,0),(.306,.076,.306),'teal',23,11)
            rosette((0,-.156,0),.274,'coral','chased',10,2)
            strand(circle((0,-.113,0),.297,'xz',44),36,.019,'ricePearl',end=.971,facets=7,lat=4)
            for i in range(-2,3):
                pearl_drop((.089*i,-.083,-.307+.014*i*i),.139-.017*abs(i),.029,'kingfisher' if i%2==0 else 'coral')
    ball((0,.089,z-.074),(1.166,1.035,.227),'claret',37,15)
    ring((0,.094,z+.038),1.044,.055,'gold','xy',56,8)

