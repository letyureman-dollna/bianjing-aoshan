"""汴京鳌山工程竖幅摄影。用 trial 试拍，用 proof 检查合成。"""
from pathlib import Path
import bpy,sys,time,math
from mathutils import Vector
from math import radians,pi,sin,cos
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from pano_panels import digest,retain
from portrait_panels import capture
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def opt(key,d):return next((v.split('=',1)[1] for v in args if v.startswith(key+'=')),d)
draft='trial' in args
proof='proof' in args
test=draft or proof
cpu='cpu' in args or test
w=int(opt('w',576 if test else 6144));h=w*5//4
assert w%48==0 and w>288 and (test or w==6144)
samples=int(opt('samples',7 if test else 144))
assert not (draft and proof) and (test or samples>=112)
choices=['song']
target=ROOT/'data/qa/portrait'
target.mkdir(exist_ok=True,parents=True)
faces={
    'song':('汴京·指间飞泉',(-9.089,-20.89,1.61,-19.09,22.821,18.312)),
}
assert all(k in faces for k in choices)
def setup(scene):
    c=scene.cycles;r=scene.render
    r.engine='CYCLES';r.film_transparent=False;r.use_border=False
    r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB'
    r.image_settings.color_depth='8' if draft else '16';r.image_settings.compression=18
    r.resolution_percentage=100;r.resolution_x=w;r.resolution_y=h
    r.pixel_aspect_x=r.pixel_aspect_y=1
    r.use_persistent_data=True;r.use_motion_blur=False
    c.samples=samples;c.use_adaptive_sampling=True
    c.adaptive_min_samples=2 if test else 24
    c.adaptive_threshold=.081 if test else .012
    c.max_bounces=5 if test else 8;c.diffuse_bounces=2 if test else 4
    c.volume_bounces=1;c.glossy_bounces=4;c.transmission_bounces=6
    c.sample_clamp_direct=28;c.sample_clamp_indirect=6
    c.use_denoising=True;c.preview_samples=15
    c.use_animated_seed=False;c.use_auto_tile=not test
    if not test:c.tile_size=1792
    if cpu:
        c.device='CPU';r.threads_mode='FIXED';r.threads=int(opt('jobs',3))
    else:
        try:
            prefs=bpy.context.preferences.addons['cycles'].preferences
            if sys.platform=='darwin':prefs.compute_device_type='METAL'
            prefs.refresh_devices()
            for d in prefs.devices:d.use=d.type==prefs.compute_device_type
            c.device='GPU' if any(d.use and d.type!='CPU' for d in prefs.devices) else 'CPU'
        except Exception:c.device='CPU'
    s=scene.view_settings
    s.view_transform='AgX';s.look='AgX - Medium High Contrast'
    for n in ['Haze','Embers','Stars','NightMoon']:
        if scene.objects.get(n):scene.objects[n].hide_render=False
    cam=bpy.data.cameras.new('月下 · 竖幅')
    cam.clip_start=.02;cam.clip_end=408;cam.dof.use_dof=True
    cam.dof.aperture_blades=9;cam.dof.aperture_fstop=.68
    cam.sensor_height=36;cam.sensor_fit='VERTICAL'
    o=bpy.data.objects.new(cam.name,cam)
    scene.collection.objects.link(o);scene.camera=o
    return o
def pose(cam,values):
    x,y,z,yaw,pitch,focal=values
    cam.location=x,y,z
    cam.rotation_euler=(pi/2+radians(pitch),0,radians(yaw))
    cam.data.lens=focal
    cam.data.dof.focus_distance=max(6,-y-4)
    bpy.context.view_layer.update()
def aim(o,at):
    o.rotation_euler=(Vector(at)-o.location).to_track_quat('-Z','Y').to_euler()
def studio(scene,city):
    assert city=='song'
    scene.world.node_tree.nodes.get('Background').inputs[1].default_value=.11
    # 单独贴合街面，鞋底低点向下展开，避免移动手持灯和灯杆。
    changed=set()
    for obj in scene.objects:
        if obj.type!='MESH' or not obj.name.startswith('Visitor_') or obj.data in changed:continue
        changed.add(obj.data)
        for point in obj.data.vertices:
            if point.co.z<.099:point.co.z-=.034*min(1.,(.099-point.co.z)/.061)
        obj.data.update()
    for o in scene.objects:
        if o.type=='LIGHT' and o.data.type=='AREA':o.visible_volume_scatter=False
    smoke=bpy.data.materials.get('烟岚')
    if smoke:
        mist=next(n for n in smoke.node_tree.nodes if n.type=='VOLUME_SCATTER')
        mist.inputs['Density'].default_value=.00272
        mist.inputs['Anisotropy'].default_value=.217
        mist.inputs['Color'].default_value=(.381,.581,.826,1)
    gl=next(n for n in scene.compositing_node_group.nodes if n.type=='GLARE')
    gl.inputs['Threshold'].default_value=1.493
    gl.inputs['Strength'].default_value=.361
    gl.inputs['Size'].default_value=.733
    def area(name,loc,look,c,e,r):
        data=bpy.data.lights.new(name,'AREA')
        data.shape='DISK';data.energy=e;data.color=c;data.size=r
        o=bpy.data.objects.new(name,data);o.location=loc;scene.collection.objects.link(o)
        o.visible_volume_scatter=False
        aim(o,look)
        return o
    # 与月面同侧的冷色轮廓光，灯阵的漫反射保留暖色。
    side=-1
    area('月色',(side*32,16,54),(-side*12,-22,0),(.268,.527,1),33100,12.3)
    area('灯山上光',(-side*21,-7,37),(0,-11,10),(1,.52,.23),5507,8.1)
    for k in (-1,1):
        area('街灯回光',(k*14,-29,6.9),(k*4,-32,1.8),(1,.38,.087),1650,4.8)
    area('水面与月色',(-9,-13,7.88),(3.5,-16,2.37),(.197,.684,1),571,1.32)
    area('水面反照',(7.8,-12,6.2),(4.88,-15.12,.31),(.2,.63,.931),624,1.27)
lantern=ROOT/'art/library/御街手灯.glb'
def silk_details(mat,g):
    # 按原有人偶的腰围和双髻加边饰。金簪和织边供近机位辨识。
    with g.at(mat):
        g.rod((-.176,.064,1.668),(.188,.068,1.727),.0091,'gold',12,.0065)
        center=Vector((-.138,.114,1.717))
        g.rod((-.146,.064,1.682),center,.006,'gold',10)
        for i in range(5):
            t=i*math.tau/5
            v=Vector((cos(t),.021,sin(t)))
            g.ball(center+v*.021,(.016,.011,.017),'ivory',14,7)
            g.rod(center,center+v*.018,.0027,'warmgold',7)
        g.ball(center+Vector((0,.013,0)),.012,'gilt',14,7)
        for x,z,s in ((-.16,1.568,1.),(-.184,1.608,.87)):
            g.tube(g.curve([center,(x,.096,1.695),(x-.009,.095,1.671),(x-.008,.079,z)],5),.0025,'gold',7)
            for e in (.012,.028,.044):g.ball((x-.008,.082,z+e),.0054,'ivory',10,6)
            g.ball((x-.008,.081,z),(.009,.009,.017*s),'jade',10,6)
        g.lathe((0,0,0),[(1.361,.201,.126),(1.395,.156,.106),(1.436,.081,.091)],'claret',36)
        g.lathe((0,0,0),[(1.393,.161,.107),(1.404,.144,.104)],'leaf',36)
        for z,x,y in ((1.025,.18,.146),(.949,.194,.157)):
            g.lathe((0,0,0),[(z-.004,x,y),(z+.004,x,y)],'oldgold',36)
        for k in (-1,1):
            e=k*.045
            p=g.curve([(.028,.156,.985),(.061+e*.29,.167,.89),(.053+e*.752,.18,.733),(.076+e,.199,.537+e),(.06+e*1.26,.215,.361+e)],7)
            g.sash(p,lambda t:.03+.009*t,'claret',(0,1,0))
            g.tube([v+Vector((0,.0028,.0)) for v in p],.0024,'warmgold',6)
            g.tube(g.curve([(.0,.154,.987),(.04*k,.185,1.04),(.08*k,.189,.995),(.03*k,.185,.989),(.0,.157,.983)],5),.01,'claret',9)
        g.ball((.01,.169,.986),(.028,.019,.021),'gold',14,7)
        g.ball((.01,.183,.986),(.016,.016,.015),'jade',14,7)

def lunar_lens(moon,center,axis,k):
    # 抵消广角直线投影在径向的伸长，天体保留圆盘形，月面仍以球体纹理和弧面照明表现。
    for pt in moon.data.vertices:
        offset=pt.co-center
        pt.co-=axis*(offset.dot(axis)*(1.-k))
    moon.data.update()

def carry(scene,people,g):
    guest,=[o for o in people if math.hypot(o.location.x+8.1726,o.location.y+18.2281)<.015]
    assert guest.name.startswith('Visitor_01')
    x,y,q=(-9.41,-17.65,2.71)
    guest.location=x,y,0;guest.scale=(.81,)*3;guest.rotation_euler.z=q
    bpy.context.view_layer.update()
    mat=guest.matrix_world.copy()
    hand=Vector((-.217,-.195,1.005))
    offset=Vector((-.53,-.241,.71))
    a=mat@(hand-.203*offset);b=mat@(hand+offset)
    old=set(bpy.data.objects)
    assert 'FINISHED' in bpy.ops.import_scene.gltf(filepath=str(lantern),import_pack_images=True,
                    merge_vertices=False,import_scene_as_collection=False)
    items=set(bpy.data.objects)-old
    base,=[o for o in items if o.parent is None]
    meshes=[o for o in items if o.type=='MESH']
    paper,=[o for o in meshes if o.name.startswith('灯衣')]
    node=next(n for n in paper.data.materials[0].node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    node.inputs['Emission Strength'].default_value=3.41
    base.rotation_mode='XYZ';base.rotation_euler.z=-.195
    scale=.139
    base.scale=(scale,)*3
    peak=max(v.co.z for o in meshes for v in o.data.vertices)*scale
    top=b-Vector((0,0,.059))
    base.location=top-Vector((0,0,peak))
    g.world=g.I;g.objects={}
    with g.batch('山前 · 一盏团灯'):
        silk_details(mat,g)
        g.rod(a,b,.015,'bamboo',13,.009)
        g.rod(b,b.lerp(a,.024),.0126,'lacquer',14)
        g.rod(a,a.lerp(b,.054),.017,'lacquer',14)
        for t in (.092,.24,.612,.942):
            g.rod(a.lerp(b,t-.0047),a.lerp(b,t+.0047),.0175-t*.0057,'oldgold',14)
        g.ball(b,.015,'gold',14,8)
        g.rod(b,top+Vector((0,0,.018)),.00385,'silk',9)
        g.ball(top+Vector((0,0,.018)),(.006,.006,.01),'gold',10,6)
        for k in (-1,1):
            g.rod(top+Vector((0,0,.021)),top+Vector((0,k*.0026,-.00235)),.00191,'silk',8)
    source=bpy.data.lights.new('近处烛光','POINT')
    source.color=(1,.378,.089)
    source.energy=4.1;source.shadow_soft_size=.153
    o=bpy.data.objects.new(source.name,source)
    o.location=base.location+Vector((-.11,-.092,.034));scene.collection.objects.link(o)
    print('灯下',guest.name,'握杆点',tuple(mat@hand),'灯腹',tuple(base.location),flush=True)

def run():
    for city in choices:
        file=ROOT/'delivery'/(city+'.blend')
        bpy.ops.wm.open_mainfile(filepath=str(file),use_scripts=False)
        scene=bpy.context.scene
        scene.frame_set(61)
        cam=setup(scene)
        print('SCENE',city,'Haze',bool(scene.objects.get('Haze')),'device',scene.cycles.device,flush=True)
        studio(scene,city)
        if city=='song':
            import pano_set,mesh as g
            g.mats={m.name:m for m in bpy.data.materials}
            g.new_collection('55 | 近水')
            for o in scene.objects:
                if o.type=='LIGHT' and abs(o.location.y+15.12)<.01 and abs(o.location.z-1.36)<.01:
                    o.data.specular_factor=0.;o.data.energy=20.;o.visible_glossy=False
            update=pano_set.water_surface(scene)
            update(61)
        visitors=[v for v in scene.objects if v.type=='MESH' and v.name.startswith('Visitor_')]
        if city=='song':carry(scene,visitors,g)
        title,p=faces[city]
        pose(cam,p)
        excluded=[]
        if city=='song':
            for obj in visitors:
                near=math.hypot(obj.location.x-p[0],obj.location.y-p[1])<2.465
                obj.hide_render=near
                if near:excluded.append(obj.name)
        print('近景避让',excluded,flush=True)
        moon=scene.objects['NightMoon']
        center=sum(map(Vector,moon.bound_box),Vector())/8
        u,v=(.26,.158)
        ray=Vector(((u-.5)*36/1.25,(.5-v)*36,-cam.data.lens)).normalized()
        position=cam.location+(cam.rotation_euler.to_quaternion()@ray)*104.6
        radial=Vector((ray.x,ray.y,0)).normalized()
        tangent=cam.rotation_euler.to_quaternion()@(radial-ray*ray.dot(radial)).normalized()
        lunar_lens(moon,center,tangent,-ray.z)
        moon.location=position-center
        cam.data.dof.aperture_fstop=.94
        if city=='song':cam.data.dof.focus_distance=9.644
        scene.view_settings.exposure=-.915

        if draft:
            dest=target/('single-'+city+'.png')
            retain(dest)
            scene.render.filepath=str(dest)
            bpy.ops.render.render(write_still=True)
            continue
        folder=target/('proof' if proof else 'final')
        dest=(folder if proof else ROOT/'delivery/附录/大画幅')/(title+'.png')
        deps=[Path(__file__),file]
        if city=='song':deps.append(lantern)
        deps.extend(ROOT/'tools'/name for name in ('portrait_panels.py','pano_panels.py','pano_set.py','mesh.py'))
        meta=dict(name=title,engine=bpy.app.version_string,frame=scene.frame_current,camera=list(p),
                  device=scene.cycles.device,samples=samples,depth=16,exposure=scene.view_settings.exposure,
                  files={x.name:digest(x) for x in deps})
        capture(scene,dest,folder/city,bpy.ops.render.render,meta)
        assert digest(file)==meta['files'][file.name]
if __name__=='__main__':run()
