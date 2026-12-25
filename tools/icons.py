"""彩结文殊、普贤及坐骑。装置姿态和衣饰取意于造像艺术。"""
from dragon import *
from trappings import saddle
import temple_beasts
from icon_carving import sculpt
from icon_forms import petal,cabochon,wick
from functools import lru_cache

@lru_cache(maxsize=6)
def read_model(key):
    root=ROOT/'art/library'/key;data=json.loads((root/f'{key}_1k.gltf').read_text())
    buf=(root/data['buffers'][0]['uri']).read_bytes()
    p=data['meshes'][0]['primitives'][0]
    def read(index):
        a=data['accessors'][index]; b=data['bufferViews'][a['bufferView']]
        n={'VEC3':3,'VEC2':2,'SCALAR':1}[a['type']]
        return np.frombuffer(buf, {5126:'f',5123:'H',5125:'I'}[a['componentType']], a['count']*n,b.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,n)
    ids=read(p['indices']).reshape(-1,3)
    vs=read(p['attributes']['POSITION'])[:,[0,2,1]].copy()
    vs[:,1]*=-1
    uv=read(p['attributes']['TEXCOORD_0']).copy();uv[:,1]=1-uv[:,1]
    return vs,ids,uv
def lion():
    temple_beasts.lion()
def elephant():
    vs,_,_=read_model('carved_wooden_elephant')
    temple_beasts.elephant(vs[:,[1,0,2]]*np.array([-41,41,35]))
def assembly(s):
    # 场景局部原点为彩台中心。左侧文殊向右伸手，右侧普贤向左。
    x,y,h=s*8.46,-9.67,1.36
    key='L' if s<0 else 'R'
    with at(T(x,y,h)):
        with batch('Lotus_'+key):
            for dz,r,d,m in [(-1.36,3.049,.47,'stone'),(-.89,2.918,.115,'gold'),(-.775,2.693,.622,'vermilion'),(-.153,2.932,.153,'gold')]:
                rod((0,0,dz),(0,0,dz+d),r,m,12)
            for r,t in ((2.917,-.084),(2.691,-.194),(2.782,-.821)):
                rail=[V((r*cos(a*tau/12),r*sin(a*tau/12),t)) for a in range(13)]
                tube(rail,.033,'chased',8)
            for i in range(24):
                a=i*tau/24
                with at(Rz(a)):
                    with at(T(0,-2.654,-.471)):
                        for way in (-1,1):
                            with at(Ry(0 if way==1 else pi)):
                                petal(.211,.301,.179,'chased' if i%2 else 'glaze','leaf',steps=8)
                        cabochon((0,-.093,0),.091,.114,'gilt' if i%2 else 'kingfisher',n=10)
                        for d in [-1,1]:
                            wick([(d*x,-.013-y,z) for x,y,z in [(.131,.102,0),(.273,.039,.103),(.306,.034,.024),(.269,.049,-.088),(.211,.061,-.043)]],.014,'chased',6,4)
                    point((0,-2.78,-.474),.139,0)
        with batch('BlueLion' if s<0 else 'WhiteElephant'):
            with at(Rz(-s*.678)):
                if s<0:lion()
                else:elephant()
                saddle(s<0)
        seat=3.406 if s<0 else 3.582
        with at(T(0,0,seat)):
            with batch('Halo_'+key):
                for r,m,w in [(1.52,'gold',.092),(1.63,'pearl',.035),(1.755,'gold',.055),(1.21,'warmgold',.032)]:
                    ring((0,.541,2.666),r,w,m,'xz',52,7)
                for i in range(48):
                    a=tau*i/48
                    with at(T(0,.55,2.666)@Ry(a)):
                        flame([(-.041,0,1.76),(.073,0,1.917),(-.052,0,2.137 if i%2 else 2.46)],.078,'gilt' if i%2 else 'gold',3)
                        with at(T(0,-.013,1.201)):
                            for d in (-1,1):
                                tube(curve([(0,0,0),(d*.064,-.014,.093),(d*.059,-.013,.196),(0,-.009,.274)],3),.008,'chased',5)
                        with at(T(0,.03,1.751)@Ry(-.094)):
                            petal(.083,.383 if i%2 else .546,.062,'chased','leaf',steps=7,sides=4,twist=-.02)
                        point((0,-.082,1.42),.1,1)
                light((0,.126,3.47),1,211,1.45,False)
            pivot,water=sculpt(s,key)
            core.info.setdefault('jets',[]).append({'key':key,'side':s,'pivot':pivot,'tips':water,'pool':webloc((-s*2.96, -5.45,-1.085))})
    light((x,-13.17,7.29),1,856,3)
    light((x+s*2.2,-9.04,5.927),2,316,2.,False)
    with batch('Basin_'+key):
        with at(T(x-s*2.96,-15.12,0)):
            lathe((0,0,0),[(.08,1.36),(.19,1.984),(.374,2.12),(.46,2.19),(.535,2.071),(.37,1.86),(.19,1.552)],'oldgold',34)
            ring((0,0,.51),2.13,.055,'gold','xy',40)
            rod((0,0,.21),(0,0,.32),1.82,'water',36)
            for i in range(28):
                with at(Rz(tau*i/28)@T(0,-1.977,.247)@Rx(.157)):
                    ball((0,0,0),(.182,.26,.199),'teal' if i%2 else 'gold',9,5)
            light((0,0,1.36),2,222,1.2,False)

