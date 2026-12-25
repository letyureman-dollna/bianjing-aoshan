"""上元灯录 | Blender 网格、坐标与按部件合批。长度以米为工作单位。"""
import os, json, sys, random, math
from math import sin,cos,sqrt,pi,tau,radians,atan2
from contextlib import contextmanager
from pathlib import Path
import bpy, numpy as np
from mathutils import Vector as V, Matrix as M, Euler

ROOT = Path(__file__).resolve().parents[1]
MAP = ROOT/'public/textures'
DATA = ROOT/'data/assets'
PUBLIC = ROOT/'public/models'
BUILD = ROOT/'art/blender'
I=M.Identity(4)
def T(x=0,y=0,z=0):return M.Translation((x,y,z))
def Rz(a):return M.Rotation(a,4,'Z')
def Ry(a):return M.Rotation(a,4,'Y')
def Rx(a):return M.Rotation(a,4,'X')
def S(x,y=None,z=None):return M.Diagonal((x,y if y!=None else x,z if z!=None else x,1))
def clamp(x,a=0,b=1):return max(a,min(b,x))
def mix(a,b,k):return a+(b-a)*k
def lerp(a,b,k):return V(a).lerp(V(b),k)
def uvbox(x,y,w=1,h=1):return lambda u,v:(x+u*w,y+v*h)
def identity(u,v):return u,v
def curve(points,n=8):
    pts=[V(p) for p in points]
    out=[]
    for i,(a,b) in enumerate(zip(pts,pts[1:])):
        p=pts[max(0,i-1)];q=pts[min(len(pts)-1,i+2)]
        for j in range(n):
            t=j/n
            out.append(a+.5*t*((b-p)+t*((p*2-a*5+b*4-q)+t*(-p+a*3-b*3+q))))
    return out+[pts[-1]]
def circle(c,r,plane='xy',steps=48,start=0,span=tau):
    axis=V(c)
    def fn(a):
        x,y=r*cos(a),r*sin(a)
        return axis+V({'xy':(x,y,0),'xz':(x,0,y),'yz':(0,x,y)}[plane])
    return [fn(start+span*i/steps) for i in range(steps+1)]

def srgb(h):
    def f(v):return v/12.92 if v<.04045 else ((v+.055)/1.055)**2.4
    return [f(int(h[i:i+2],16)/255) for i in (0,2,4)]+[1.]
# 色号、金属度、粗糙度、自发光强度、表面贴图
palette = {
 "vermilion":("d54a2a",.05,.34,0,"timber"), "carmine":("8e2119",.08,.4,0,"timber"),
 "cedar":("985529",0,.51,0,"timber"), "beam":("522119",.06,.4,0,"timber"),
 "copper":("bd692e",.63,.4,0,"timber"),"lacquer":("2b1817",.28,.35,0,"timber"),
 "oldgold":("bf792a",.69,.34,.018,"satin"),"gold":("f5bc58",.64,.25,.065,"satin"),
 "warmgold":("ffcc76",.48,.34,.18), "leaf":("ffe09b",.62,.21,.2),
 "gilt":("ffac36",.32,.32,.72), "amber":("ff8328",.02,.48,3.9),
 "pearl":("ffd684",.05,.4,4.7), "flame":("fff2c3",.02,.32,9),
 "redglass":("ff3209",.02,.33,2.5), "blueglass":("72e4ef",.16,.28,1.65),
 "opal":("e5ffff",.12,.26,1.4), "window":("ff9e40",.05,.5,1.3,"satin"),
 "silkuk":("ffe283",.02,.46,.55,"satin"), "ginger":("ef6e20",.03,.74,.3,"satin"),
 "silk":("c8241d",.04,.51,0,"satin"),"claret":("7d191a",.04,.5,0,"satin"),
 "turquoise":("39938a",.21,.42,0,"satin"),"teal":("216f67",.27,.47,0,"satin"),
 "jade":("1b5755",.24,.28), "eaves":("287077",.38,.42), "tile":("19313d",.21,.41),
 "indigo":("102433",.22,.43),"ink":("120e12",0,.53),"charcoal":("281f24",0,.5),
 "black":("090a0d",.1,.31), "clay":("9e4033",0,.8),"earth":("463333",0,.84),
 "chalk":("c7ae8e",0,.72,0),"stone":("74818a",.09,.64,0,"mountain"),
 "pale":("afbfbe",.08,.57,0,"mountain"),"cliff":("4b7874",.06,.77,0,"mountain"),
 "rock":("376059",.07,.66,0,"mountain"),"deep":("233d45",.04,.71,0,"mountain"),
 "bamboo":("a86e3c",0,.63,0,"timber"),"twine":("c3915f",0,.71),
 "pine":("1d422c",0,.81),"leaves":("34604a",0,.77),
 "ivory":("fff1cb",.12,.41),"face":("f2b57c",.1,.46),"skin":("dc9764",.03,.49),
 "porcelain":("ede3cc",.2,.25),"lion":("47938b",.32,.34),
 "fresco":("ffffff",.03,.66,.17,"silk"),"pattern":("ffffff",.05,.58,.048,"silk"),
 "brocade":("ffefc1",.1,.5,.13,"silk"),
 "tablet":("39181b",.201,.333,.041,"roughwood"),
 "inscription":("ffe197",.541,.26,.542,"patina"),
 "raisedEdge":("ffc15f",.812,.216,.203,"patina"),
 "redLinen":("b0291c",.071,.588,.048,"satin"),
 "cedarCut":("965738",.08,.527,.005,"roughwood"),
 "darkBrass":("804324",.673,.356,.007,"patina"),
 "agedIron":("402924",.558,.472,0,"patina"),
 "polishedRope":("c78749",.044,.635,0,"roughwood"),
 "jin":("fff9ed",.052,.56,.055,"weaves"),
 "jinEdge":("f9d289",.19,.45,.082,"weaves"),
 "paintedPane":("ffffff",.018,.62,2.85,"blossom"),
 "litCloth":("ed3e18",.064,.61,.939,"satin"),
 "greenBough":("244b38",.068,.57,0,"satin"),
 "water":("426d7a",.47,.18), "cascade":("9bdce6",.13,.16,.26),
 "shade":("11161d",0,.71),"shadow":("10141c",.09,.33),
 "plum":("a45d67",.05,.57),"robes":("516a81",.05,.59),
 "peach":("e6846d",0,.62),"linen":("a99269",.02,.8),
 "bottle":("344f54",.02,.64),"moss":("687451",.02,.66),"smalt":("2c5b86",.18,.48)
}
for k,v in zip(["Red","Ivory","Orange","Peacock","White","Pink"],["ff3a0d","ffd07a","ff8322","31e4e3","dbf8ff","ff7094"]):palette["paper"+k]=(v,.04,.48,3.85)

palette={k:d if len(d)>3 else d+(0,) for k,d in palette.items()}

for k in ('cedar','beam','lacquer','bamboo','twine','vermilion','carmine'):
    palette[k]=palette[k][:4]+('roughwood',)
for k in ('gold','oldgold','copper','warmgold','leaf','gilt'):
    palette[k]=palette[k][:4]+('patina',)
import icon_materials
palette.update(icon_materials.surfaces)
palette.update({
    'kilnJade':('287077',.276,.316,.014),
    'kilnBlue':('19313d',.189,.373,.009),
    'kilnBody':('214e58',.218,.363,.013)
})
def make_materials():
    global mats
    mats={}
    for k,d in palette.items():
        mat=bpy.data.materials.new(k);mat.use_nodes=True
        col=srgb(d[0]);mat.diffuse_color=col
        b=mat.node_tree.nodes.get('Principled BSDF')
        for key,val in [('Base Color',col),('Metallic',d[1]),('Roughness',d[2]),('Emission Color',col),('Emission Strength',float(d[3]))]:
            b.inputs[key].default_value=val
        if k in icon_materials.surfaces:icon_materials.glaze(k,b)
        mats[k]=mat
    (PUBLIC/'palette.json').write_text(json.dumps(palette,indent=1))
def bind():
    cache={}
    for k,mat in mats.items():
        data=palette[k]
        if len(data)<5 and k not in icon_materials.finish and not k.startswith("kiln"):continue
        nodes=mat.node_tree.nodes;link=mat.node_tree.links.new
        bs=nodes.get('Principled BSDF')
        def inp(node,slot,a):link(node.outputs[0],slot.inputs[a])
        def image(name,x,y,color=True):
            if name not in cache:
                im=bpy.data.images.load(str(MAP/(name+'.webp')),check_existing=True)
                if not color:im.colorspace_settings.name='Non-Color'
                cache[name]=im
            tex=nodes.new('ShaderNodeTexImage');tex.image=cache[name];tex.location=(x,y)
            return tex
        if k.startswith("kiln"):
            from eave_nodes import ceramic
            ceramic(k,bs,nodes,link,image)
            continue
        if len(data)<5:
            icon_materials.ground(k,bs,nodes,link,image)
            continue
        n=data[4];atlas=n in ['silk','weaves','blossom','gesso','kasaya','dragon']
        tex=image(n if atlas else n+'-color',-880,440)
        if atlas:
            inp(tex,bs,'Base Color');inp(tex,bs,'Emission Color')
            if n in ('kasaya','gesso','dragon'):icon_materials.bind_pigment(n,k,nodes,link,image,tex,bs)
            continue
        m=nodes.new('ShaderNodeMixRGB');m.blend_type='MULTIPLY';m.inputs[0].default_value={'satin':.23,'roughwood':.71,'patina':.44,'mountain':.64}.get(n,.4)
        m.inputs[1].default_value=srgb(data[0]);m.location=(-570,470)
        inp(tex,m,2);inp(m,bs,'Base Color')
        t=image(n+'-normal',-1000,40,False);nm=nodes.new('ShaderNodeNormalMap')
        nm.inputs['Strength'].default_value=.54 if n in ['mountain','roughwood'] else .27;nm.location=(-520,10)
        inp(t,nm,'Color');inp(nm,bs,'Normal')
        t=image(n+'-rough',-1040,-270,False);m=nodes.new('ShaderNodeMath');m.operation='MULTIPLY_ADD';m.inputs[1].default_value=.27;m.inputs[2].default_value=.78*data[2];m.location=(-500,-280)
        inp(t,m,0);inp(m,bs,'Roughness')
        if k in icon_materials.finish:icon_materials.ground(k,bs,nodes,link,image)
def medallion(i,rep=1):
    x=(i%2)*.5+.004;y=(1-i//2)*.5+.004
    return uvbox(x,y,.492,.492)
def new_collection(n):
    global col
    col=bpy.data.collections.new(n);bpy.context.scene.collection.children.link(col)
    return col
def init(seed=42):
    global objects,lamps,points,lights,planes,info,prototypes,matx,pendants,world,instances
    random.seed(seed);objects={};lamps=[];points=[];lights=[];planes=[];info={};prototypes={};pendants=[];world=I;instances=[]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    make_materials()
    new_collection('01 | 灯棚')
    bpy.context.preferences.filepaths.save_version=0
class Mesh:
    def __init__(self,n,origin=(0,0,0)):
        self.v=[];self.f=[];self.m=[];self.u=[];self.s=[];self.n=n;self.origin=V(origin)
    def poly(self,face,ma,uv=None,smooth=False):
        self.f.append(face);self.m.append(ma);self.s.append(smooth)
        if uv is None:
            uv=((0,0),(1,0),(1,1),(0,1))[:len(face)] if len(face)<=4 else [(0,0)]*len(face)
        self.u.extend(uv)
    def finish(self):
        if not self.f:return
        mesh=bpy.data.meshes.new(self.n)
        mesh.from_pydata(self.v,[],self.f)
        slots={k:i for i,k in enumerate(dict.fromkeys(self.m))}
        for k in slots:mesh.materials.append(mats[k])
        mesh.polygons.foreach_set('material_index',np.asarray([slots[x] for x in self.m],dtype=np.int32))
        mesh.polygons.foreach_set('use_smooth',np.array(self.s,dtype=bool))
        if len(self.u)!=len(mesh.loops):raise ValueError([self.n,len(self.u),len(mesh.loops)])
        mesh.uv_layers.new(name='SilkUV').data.foreach_set('uv',np.array(self.u,dtype=np.float32).flatten())
        mesh.update()
        obj=bpy.data.objects.new(self.n,mesh);obj.location=self.origin;col.objects.link(obj);objects[self.n]=obj
        return obj
@contextmanager
def batch(name,origin=(0,0,0)):
    global mesh
    old=globals().get('mesh')
    mesh=Mesh(name,world@V(origin))
    yield mesh
    mesh.finish()
    mesh=old
@contextmanager
def at(tr):
    global world
    prev=world;world=prev@tr
    yield
    world=prev
def verts(ps):
    base=len(mesh.v)
    trans=T(*(-mesh.origin))@world
    mesh.v.extend([tuple(trans@V(p)) for p in ps]);return base
def grid(rows,ma,uv=identity,sm=True,flip=False):
    ny=len(rows)-1;nx=len(rows[0])-1
    if not nx or not ny:return
    start=verts([p for row in rows for p in row])
    for j in range(ny):
        a=j/ny;b=(j+1)/ny
        for i in range(nx):
            x=i/nx;y=(i+1)/nx
            k=start+j*(nx+1)+i
            ids=(k,k+1,k+nx+2,k+nx+1);uvs=(uv(x,a),uv(y,a),uv(y,b),uv(x,b))
            mesh.poly(ids[::-1] if flip else ids,ma,uvs[::-1] if flip else uvs,sm)
def face(ps,ma,uv=identity,flip=False):
    start=verts(ps)
    idx=list(range(start,start+len(ps)))
    coords=[uv(*p) for p in [(0,0),(1,0),(1,1),(0,1)][:len(ps)]] if len(ps)<5 else None
    mesh.poly(idx[::-1] if flip else idx,ma,coords)
def box(c,d,ma,uv=identity):
    x,y,z=c;a,b,h=[s/2 for s in d]
    i=verts([(x+r*a,y+s*b,z+t*h) for t in (-1,1) for s in (-1,1) for r in (-1,1)])
    uvs=[uv(*s) for s in [(0,0),(1,0),(1,1),(0,1)]]
    for f in ((0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6),(4,5,7,6),(2,3,1,0)):
        mesh.poly(tuple(i+q for q in f),ma,uvs)
def beam(a,b,w,h,ma):
    v=V(b)-V(a)
    if v.length<.0001:return
    with at(T(*lerp(a,b,.5))@v.to_track_quat('Z','Y').to_matrix().to_4x4()):
        box((0,0,0),(w,h,v.length),ma)
def lathe(c,profile,ma,n=12,uv=identity,phase=0,sm=True):
    x,y,z=c
    rows=[[(x+r*cos(tau*i/n+phase),y+(p[0] if len(p)>0 else r)*sin(tau*i/n+phase),z+h) for i in range(n+1)] for h,r,*p in profile]
    grid(rows,ma,uv,sm)
def ball(c,r,ma,n=12,k=7,uv=identity):
    x,y,z=[r]*3 if isinstance(r,(float,int)) else r
    profile=[]
    for i in range(k+1):
        a=pi*(i/k-.5);profile.append((z*sin(a),x*max(.0001,cos(a)),y*max(.0001,cos(a))))
    lathe(c,profile,ma,n,uv)
def rod(a,b,r,ma,n=8,r2=None,caps=True):
    x=V(a);y=V(b);v=y-x
    if v.length<.00001:return
    r2=r if r2==None else r2
    ax=v.normalized()
    aa=(V((0,1,0)) if abs(ax.y)<.9 else V((0,0,1))).cross(ax).normalized()
    bb=ax.cross(aa)
    ring=[aa*cos(tau*i/n)+bb*sin(tau*i/n) for i in range(n+1)]
    start=len(mesh.v)
    grid([[x+e*r for e in ring],[y+e*r2 for e in ring]],ma,sm=n>=7)
    if caps:
        mesh.poly(list(range(start,start+n))[::-1],ma)
        mesh.poly(list(range(start+n+1,start+2*n+1)),ma)
def tube(ps,r,ma,n=7,uv=identity):
    if len(ps)<2:return
    path=[V(p) for p in ps];rows=[]
    for i,p in enumerate(path):
        ax=(path[min(i+1,len(path)-1)]-path[max(i-1,0)]).normalized()
        if i==0:aa=(V((0,1,0)) if abs(ax.y)<.9 else V((0,0,1))).cross(ax).normalized()
        else:aa=bb.cross(ax).normalized()
        bb=ax.cross(aa)
        rr=r(i/(len(ps)-1)) if callable(r) else r
        rows.append([p+rr*(aa*cos(tau*j/n)+bb*sin(tau*j/n)) for j in range(n+1)])
    grid(rows,ma,uv)
def ring(c,r,w,ma,plane='xy',k=32,n=6):
    tube(circle(c,r,plane,k),w,ma,n)
def sash(ps,w,ma,normal=(0,1,0),uv=identity,edge=None):
    out=[]
    for i,p in enumerate(ps):
        axis=(V(ps[min(i+1,len(ps)-1)])-V(ps[max(0,i-1)])).normalized()
        across=V(normal).cross(axis).normalized()
        size=w(i/(len(ps)-1)) if callable(w) else w
        out.append([V(p)-size*across/2,V(p)+size*across/2])
    grid(out,ma,uv,flip=True)
    if edge:
        for s in (0,1):tube([row[s] for row in out],.015,edge,4)
def webloc(v):
    x,y,z=world@V(v);return [round(x,4),round(z,4),round(-y,4)]
def point(c,size=.12,color=0,route=0,part=0,pin=None):
    if pin is not None:
        # 把灯架相对灯心的偏移量以毫米记下。转场和分级显示都从同一只铜脚接出。
        pos=world.to_3x3()@(V(pin)-V(c))
        row=info.setdefault('wickArms',[])
        if len(row)<len(points):row.extend([None]*(len(points)-len(row)))
        row.append([round(k*1000) for k in (pos.x,pos.z,-pos.y)])
    points.append(webloc(c)+[round(size,4),color,round(route,4),part])
def lamp(c,r=.5,style=0,kind=0,route=0,part=0,seat=False):
    if seat:info.setdefault('seated',[]).append(len(lamps))
    lamps.append(webloc(c)+[round(r,4),style,kind,round(route,4),part])
def light(c,color,energy,radius,visible=True):
    lights.append(webloc(c)+[color,energy,radius,visible])
def reuse(name,transform,tag=None):
    proto=objects[name]
    new=bpy.data.objects.new(tag or name+'_copy',proto.data)
    new.matrix_world=world@transform
    col.objects.link(new);objects[new.name]=new
    return new
def write_manifest(name):
    (PUBLIC/(name+'.json')).write_text(json.dumps(dict(lamps=lamps,points=points,lights=lights,info=info),separators=(',',':'),ensure_ascii=False))
def export(name):
    bpy.context.view_layer.update()
    if info.get("eaves"):
        from eaves import arrange
        arrange()
    write_manifest(name)
    print(name,'lamps',len(lamps),'dots',len(points),'verts',sum(len(x.vertices) for x in bpy.data.meshes),'parts',len(objects),flush=True)
    bpy.ops.export_scene.gltf(filepath=str(DATA/(name+'.glb')),export_format='GLB',export_animations=False,export_yup=True,export_cameras=False,export_lights=False,export_extras=True,export_materials='EXPORT')

