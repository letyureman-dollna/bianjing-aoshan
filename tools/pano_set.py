"""环游摄影棚。重用工程内的灯具、观众、木作材质。背街人流和接水纹由本作补入。"""
import bpy,math,random
import mesh as g
import lantern_install as fixture
from math import tau,pi
from mathutils import Vector
from figures import join_crowd
from architecture import hanging,stand_lamp
import numpy as np

def install(scene,city):
    assert city=='song'
    g.world=g.I;g.objects={};g.lamps=[];g.lights=[];g.info={}
    g.mats={m.name:m for m in bpy.data.materials}
    random.seed(1719)
    col=g.new_collection('55 | 全景 · 回望御街')
    rr=random.uniform
    def light(name,p,color,w,r,at=None):
        data=bpy.data.lights.new(name,'AREA' if at else 'POINT')
        data.color=color;data.energy=w
        if at:data.shape='DISK';data.size=r
        else:data.shadow_soft_size=r
        obj=bpy.data.objects.new(name,data);col.objects.link(obj)
        obj.location=p
        if at:obj.rotation_euler=(Vector(at)-Vector(p)).to_track_quat('-Z','Y').to_euler()
    # 后场保留视线。沿檐下、护栏边布置近处照明，远处补稀疏观众。
    with g.batch('回望·檐下灯彩'):
        for side in (-1,1):
            for yi in range(5):
                y=-60-yi*9.71
                x=side*(13.62+.789*yi)
                stand_lamp(x,y,3.07+.487*(yi%2),.43)
                if yi<4:hanging((x,y,3.02),(x+side*.789,y-9.71,3.03),.36,5,.227,-1,-1)
            for i in range(4):
                x=side*(i*4.16)
                hanging((x,-105.29,12.78),(x+side*4.16,-105.29,12.78),.49,3,.451,-1,-1)
                g.rod((x,-105.29,6.41),(x,-105.29,12.78),.13,'vermilion',9)
                g.rod((x,-105.29,12.78),(x+side*4.16,-105.29,12.78),.112,'gold',9)
            g.rod((side*16.64,-105.29,6.34),(side*16.64,-105.29,12.78),.14,'vermilion',9)
        for i in range(-3,4):
            x=i*5.12
            g.rod((x,-105.28,6.25),(x,-105.28,6.89),.118,'vermilion',9)
            g.rod((x,-105.28,6.89),(x,-104.45,6.89),.087,'gold',7)
            # 挑杆下的双股绳从灯顶提环出发，在杆端系结。
            anchor=(x,-104.45,6.89)
            center=(x,-104.45,5.292)
            fixture.join(center,.808,0,anchor,detail=True)
            for y in (-105.17,-104.58,-104.46):
                g.ring((x,y,6.89),.087,.013,'chased','xz',24,7)
            g.tube(g.curve([(x,-105.28,6.34),(x,-105.12,6.61),(x,-104.89,6.75),(x,-104.64,6.865)],7),.035,'oldgold',9)
            g.lamp(center,.808,0,0 if i%2 else 1)
            light('城楼红灯',(x,-103.4,5.04),(1.,.302,.105),217,1.15)
        light('门楼檐影',(0,-87.8,18.75),(1.,.531,.255),8231,13.1,(0,-106,10))
        light('宫墙月色',(-18,-92,29.237),(.27,.531,1.),12336,14.,(0,-84,3.4))
        for side in (-1,1):
            light('檐下灯火',(side*11.,-67,8.),(1.,.371,.138),1760,9.,(side*9.2,-65.33,1.18))
            light('林立灯火',(side*12.,-44,8.),(1.,.472,.174),1286,7.,(side*7.,-39.7,1.52))
        used=[]
        for _ in range(256):
            y=rr(-103,-56.6);x=rr(-21.77,21.77)
            if abs(x)<max(1.483,4.145+.074*(y+56.6)) or abs(abs(x)-(13.62-.081*(y+60)))<.75:continue
            if min([24]+[(x-a)**2+(y-b)**2 for a,b in used])<.966:continue
            used.append((x,y))
            join_crowd(x,y,0,rr(.786,1.113),pi+rr(-.98,.98),None,random.random()<.28)
    def add(key,c,r,a):
        me=bpy.data.meshes.get(key)
        if me is None:me=next((o.data for o in scene.objects if o.type=='MESH' and o.name.split('.')[0]==key),None)
        if me is None:raise KeyError(key)
        o=bpy.data.objects.new('回望·'+key,me);col.objects.link(o);o.location=c
        o.rotation_euler.z=a;o.scale=(r,)*3
    for x,z,y,r,a,i in g.info['visitors']:add('Visitor_%02d'%i,(x,-y,z),r,a)
    from lantern_library import hang
    for i,entry in enumerate(g.lamps):
        hang(col,None,entry,i in g.info.get('seated',[]))
    for x,z,y,k,e,r,v in g.lights:light('回望·街灯',(x,-y,z),(1.,.381,.167),128,.467)
    print('STREET',len(used),len(g.lamps),flush=True)
    if city=='song':
        # 盆边实灯的镜面反射通过微小波面打散，避免把点光源画成一片圆斑。
        for o in scene.objects:
            if o.type=='LIGHT' and abs(o.location.y+15.12)<.01 and abs(o.location.z-1.36)<.01:
                o.data.specular_factor=0.
                o.data.energy=20.
                o.visible_glossy=False
        scene.objects['NightMoon'].location+=Vector((-10.45,0.,3.842))
        return water_surface(scene)
    return None

def water_surface(scene):
    mat=bpy.data.materials.new('飞泉·五重涟漪');mat.use_nodes=True
    mat.cycles.emission_sampling='NONE'
    nt=mat.node_tree;n=nt.nodes;link=nt.links.new
    bs=n.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(.011,.057,.076,1)
    bs.inputs['Transmission Weight'].default_value=.274;bs.inputs['IOR'].default_value=1.333
    bs.inputs['Roughness'].default_value=.046;bs.inputs['Coat Weight'].default_value=.42
    bs.inputs['Coat Roughness'].default_value=.066
    geom=n.new('ShaderNodeNewGeometry');geom.location=(-1100,370)
    noise=n.new('ShaderNodeTexNoise');noise.location=(-788,340)
    link(geom.outputs['Position'],noise.inputs['Vector'])
    noise.inputs['Scale'].default_value=32.;noise.inputs['Detail'].default_value=2.23
    bump=n.new('ShaderNodeBump');bump.location=(-399,100)
    bump.inputs['Strength'].default_value=.22;bump.inputs['Distance'].default_value=.0046
    link(noise.outputs['Fac'],bump.inputs['Height'])
    for slot in ['Normal','Coat Normal']:link(bump.outputs['Normal'],bs.inputs[slot])
    density=n.new('ShaderNodeAttribute');density.attribute_name='froth';density.location=(-690,709)
    power=n.new('ShaderNodeMath');power.operation='MULTIPLY';power.location=(-468,580)
    link(density.outputs['Fac'],power.inputs[0]);link(noise.outputs['Fac'],power.inputs[1])
    link(power.outputs[0],bs.inputs['Emission Strength'])
    bs.inputs['Emission Color'].default_value=(.69,1.17,1.59,1.)
    # 极坐标网格均匀分段，水面实际起伏随五个落点叠加。近岸平滑衰减。
    count=304;sectors=640
    r=np.repeat(np.linspace(.0001,1.863,count),sectors)
    angle=np.tile(np.arange(sectors)*(tau/sectors),count)
    u=r*np.cos(angle);v=r*np.sin(angle)
    indices=np.arange(len(r)-sectors);nexts=indices+1-(indices%sectors==sectors-1)*sectors
    faces=np.column_stack((indices,indices+sectors,nexts+sectors,nexts)).tolist()
    pairs=[]
    for k in (-1,1):
        basin=scene.objects['Basin_'+('L' if k<0 else 'R')]
        for m in basin.material_slots:
            if m.material.name.split('.')[0]=='water':
                m.material=g.mats['oldgold']
                # 旧液面置入水下，仅保留水磨铜盆作反射底。
                for vert in basin.data.vertices:
                    if vert.co.z>.299 and vert.co.z<.34 and abs(vert.co.z-.32)<.001:vert.co.z=.248
        m=bpy.data.meshes.new('飞泉·涟漪')
        x=u+k*5.5;y=v-15.12
        m.from_pydata(np.column_stack((x,y,np.full_like(r,.32))).tolist(),[],faces)
        m.polygons.foreach_set('use_smooth',np.ones(len(faces),bool))
        m.materials.append(mat);m.update()
        m.attributes.new(name='froth',type='FLOAT',domain='POINT')
        ob=bpy.data.objects.new('飞泉·水面',m);g.col.objects.link(ob)
        pairs.append((m,x,y))
    def update(frame):
        dg=bpy.context.evaluated_depsgraph_get()
        for prefix,(m,x,y) in zip(['文殊','普贤'],pairs):
            h=np.zeros_like(x);foam=np.zeros_like(x)
            for i in range(5):
                o=scene.objects[prefix+'·水线 '+str(i+1)].evaluated_get(dg)
                point=sum((o.matrix_world@a.co for a in o.data.vertices[-6:]),Vector((0,0,0)))/6.
                assert abs(point.z-.321)<.002,point[:]
                d=np.hypot(x-point.x,y-point.y)
                a=np.arctan2(y-point.y,x-point.x)
                ripples=d*(32.21+i*1.078)-.62*frame+i*3.171+.458*np.sin(a*7+i)+.246*np.sin(13*a-d*26)
                h+=.0058*np.exp(-d*1.67)*np.sin(ripples)+.0034*np.exp(-d*3.2)*np.sin(48*d-frame*.25+1.74*np.cos(6*a))
                h+=.0291*np.exp(-((d-.077)/.036)**2)-.0173*np.exp(-(d/.047)**2)
                foam+=np.exp(-d*8.4)*(.626+.427*np.cos(19*a+5.7*np.cos(4*a+32*d))+.972*np.sin(71*d+4*a)**2)
            h+=.001288*np.sin(13*x+y*11)*np.sin(14*y-6*x)
            xyz=np.column_stack((x,y,.321+np.clip((1.864-r)*4,0,1)*h))
            m.vertices.foreach_set('co',np.asarray(xyz,np.float32).ravel())
            m.attributes['froth'].data.foreach_set('value',np.asarray(foam*1.994,np.float32))
            m.update()
    return update

