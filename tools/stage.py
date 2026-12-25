"""Blender Cycles 交付场景。把散布实例、发光材质、实灯、接水池、摄影机与合成一并打包。"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
import mesh as core
import motion,lantern_paper
from mesh import *
from random import random as rnd, uniform as rand
args=sys.argv[sys.argv.index('--')+1:]
name='song'
assert args and args[0]==name
out=ROOT/'delivery'
if 'staged' in args:
    out=ROOT/'data/qa/validation/staged'
    out.mkdir(parents=True,exist_ok=True)
save='save' in args
draft='draft' in args
random.seed(2026)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.open_mainfile(filepath=str(BUILD/(name+'-parts.blend')))
scene=bpy.context.scene
scene.name='汴京鳌山'
main=json.loads((PUBLIC/(name+'.json')).read_text())
street=json.loads((PUBLIC/'city.json').read_text())
def bp(v):return V((v[0],-v[2],v[1]))
def obj(n,mesh,c=None):
    a=bpy.data.objects.new(n,mesh);(c or core.col).objects.link(a);return a
def emit(color,n,energy):
    mat=bpy.data.materials.new(n);mat.use_nodes=True
    p=mat.node_tree.nodes.get("Principled BSDF");p.inputs['Base Color'].default_value=srgb(color)
    p.inputs['Emission Color'].default_value=srgb(color);p.inputs['Emission Strength'].default_value=energy
    mat.cycles.emission_sampling='NONE'
    return mat
def lamp(c,color,energy,r,name='灯',area=False):
    L=bpy.data.lights.new(name,'AREA' if area else 'POINT')
    L.color=srgb(color)[:3];L.energy=energy
    if area:L.shape='DISK';L.size=r
    else:L.shadow_soft_size=r
    o=obj(name,L);o.location=c;return o
def aim(o,p):
    o.rotation_euler=(V(p)-o.location).to_track_quat('-Z','Y').to_euler()
    return o
def group(n):return core.new_collection(n)
def open_library(key,classes):
    with bpy.data.libraries.load(str(BUILD/(key+'-parts.blend')),link=False) as (lib,sub):
        if classes:
            sub.collections=[c for c in lib.collections if c[0].isdigit()]
        else:sub.meshes=lib.meshes
    if classes:
        for col in sub.collections:
            if col:scene.collection.children.link(col)
    else:return {m.name.split('.')[0]:m for m in sub.meshes if m}
def scatter(key,data,library):
    group('40 | '+key+' · 挂灯')
    from lantern_library import hang
    seats=set(data['info'].get('seated',[]))
    for i,entry in enumerate(data['lamps']):
        hang(core.col,library,entry,i in seats)
    group('41 | '+key+' · 观者')
    for x,z,y,r,a,i in data['info'].get('visitors',[]):
        idx='Visitor_%02d'%i;o=obj(idx,library[idx]);o.location=(x,-y,z);o.scale=(r,)*3;o.rotation_euler.z=a
    group('42 | '+key+' · 灯焰')
    colors=['ff9736','ffe39b','ff401a','69f2f7','efeaff','ff655a']
    from array_lights import color_flame,group_lights
    for i,col in enumerate(colors):
        if 'Fire'+str(i) not in core.mats:
            mat=emit(col,'Fire'+str(i),4.24)
            color_flame(mat)
            core.mats['Fire'+str(i)]=mat
    samples=data['points']
    fixtures=[]
    sconces=set(data['info'].get('sconces',[]))
    ridge=set(data['info'].get('crestFlames',[]))
    for k in range(0,len(samples),6500):
        with batch('LightWicks_'+str(k)):
            for idx,(x,z,y,r,color,*_) in enumerate(samples[k:k+6500],k):
                c=V((x,-y,z));r*=.75
                if idx in sconces or idx in ridge:
                    fixtures.append(('wick',idx,c,r/.75,color))
                    continue
                if key=='灯山' and len(_)>1 and _[1] in (1,2):
                    from dragon_holders import warm_flame
                    warm_flame(c,r/.75,'Fire'+str(color),r/.75>.067)
                    continue
                if key=='灯山' and ((abs(abs(x)-8.46)<1.48 and abs(y-9.202)<.002 and 5.8<z<9.2) or (abs(abs(x)-22.9)<.003 and abs(y-15.301)<.003) or (abs(y-1.706)<.001 and abs(z-19.843)<4.29)):
                    from mast_trim import near_flame
                    near_flame(c,r,'Fire'+str(color))
                    continue
                form='cup' if _[1] in (3,4) else 'star'
                fixtures.append((form,idx,c,r,color))
    group_lights(key,fixtures,data['info'].get('wickArms',[]))
    group('43 | '+key+' · 局部照明')
    for x,z,y,k,e,r,visible in data['lights']:
        lamp((x,-y,z),['ff8c3e','ffd689','60dbff','ff451c'][k],e*(.96 if visible else .832),r*.48,'火光')
    # 灯组补光。小灯本身执行间接光采样。
    for j,(x,z,y,r,style,kind,*_) in enumerate(data['lamps']):
        if r<.397 or j%3!=0:continue
        lamp((x,-y-.58*r,z-.683*r),['ff6c27','ffbd66','ff8822','55fdff','cbf6ff','ff7899'][kind],r*r*135,.52*r,'灯笼')
def water():
    group('44 | 手指飞泉 · 示意')
    core.mats['foam']=emit('cfeffe','水花',.74)
    m=core.mats['cascade']=emit('a7e4ee','cascade',.768)
    p=m.node_tree.nodes.get("Principled BSDF")
    p.inputs['Transmission Weight'].default_value=.812;p.inputs['IOR'].default_value=1.333
    p.inputs['Roughness'].default_value=.064
    p.inputs['Coat Weight'].default_value=.444
    p.inputs['Coat Roughness'].default_value=.032
    nodes=m.node_tree.nodes;wire=m.node_tree.links.new
    coords=nodes.new('ShaderNodeNewGeometry');coords.location=(-1320,-440)
    noise=nodes.new('ShaderNodeTexNoise');noise.location=(-1040,-460)
    noise.noise_dimensions='4D'
    noise.inputs['Scale'].default_value=9.27
    noise.inputs['Detail'].default_value=3.21
    for frame,sample in [(1,0.),(385,67.)]:
        noise.inputs['W'].default_value=sample
        noise.inputs['W'].keyframe_insert('default_value',frame=frame)
    wire(coords.outputs['Position'],noise.inputs['Vector'])
    bump=nodes.new('ShaderNodeBump');bump.location=(-620,-417)
    bump.inputs['Strength'].default_value=.242
    bump.inputs['Distance'].default_value=.022
    wire(noise.outputs['Fac'],bump.inputs['Height'])
    wire(bump.outputs['Normal'],p.inputs['Normal'])
    wire(bump.outputs['Normal'],p.inputs['Coat Normal'])
    gloss=nodes.new('ShaderNodeValToRGB');gloss.location=(-688,116)
    gloss.color_ramp.elements[0].position=.393
    gloss.color_ramp.elements[0].color=(.012,.067,.155,1.)
    gloss.color_ramp.elements[1].position=.665
    gloss.color_ramp.elements[1].color=(1.87,3.11,4.19,1.)
    e=gloss.color_ramp.elements.new(.576);e.color=(.156,.484,.737,1.)
    wire(noise.outputs[0],gloss.inputs['Fac'])
    wire(gloss.outputs[0],p.inputs['Emission Color'])
    p.inputs['Emission Strength'].default_value=1.082
    for k in (-1,1):
        aim(lamp((k*9.5,-13.141,7.536),'aee6ff',104,1.56,'水光',True),(k*6.53,-14,3.48))
    aim(lamp((-3,18.712,26.5),'ffdea1',806,4.383,'辘轳反光',True),(0,14.76,24.91))
    motion.moving(name,scene)
    import hoist_look
    hoist_look.setup(scene)
def paving():
    group('50 | 潮湿街面')
    mat=bpy.data.materials.new('青石板');mat.use_nodes=True;core.mats['Street']=mat
    with batch('StoneStreet'):
        face([(-153,-153,-.012),(153,-153,-.012),(153,153,-.012),(-153,153,-.012)],'Street',uvbox(0,0,39,39))
    nodes=mat.node_tree.nodes;links=mat.node_tree.links
    def connect(a,k,b,t):links.new(a.outputs[k],b.inputs[t])
    def image(s,h):
        o=nodes.new('ShaderNodeTexImage');o.image=bpy.data.images.load(str(MAP/('paving-'+s+'.webp')),check_existing=True);o.location=(-1100,h)
        if s!='color':o.image.colorspace_settings.name='Non-Color'
        return o
    bs=nodes.get('Principled BSDF')
    bs.inputs['Coat Weight'].default_value=.71;bs.inputs['Coat Roughness'].default_value=.091
    bs.inputs['Metallic'].default_value=.178
    m=nodes.new('ShaderNodeMixRGB');m.blend_type='MULTIPLY';m.inputs[0].default_value=.72;m.inputs[1].default_value=(.185,.222,.274,1);m.location=(-371,410)
    connect(image('color',460),0,m,2);connect(m,0,bs,'Base Color')
    n=nodes.new('ShaderNodeNormalMap');n.location=(-444,-280);n.inputs['Strength'].default_value=.68
    connect(image('normal',-165),0,n,'Color');connect(n,0,bs,'Normal');connect(n,0,bs,'Coat Normal')
    mix=nodes.new('ShaderNodeMath');mix.operation='MULTIPLY';mix.inputs[1].default_value=.46;mix.location=(-450,55)
    connect(image('rough',131),0,mix,0);connect(mix,0,bs,'Roughness')
def sky():
    group('51 | 晚空与月光')
    w=scene.world;w.use_nodes=True
    n=w.node_tree.nodes;l=w.node_tree.links
    b=n.get('Background')
    en=n.new('ShaderNodeTexEnvironment');en.location=(-900,0)
    en.image=bpy.data.images.load(str(ROOT/'art/maps/sky.hdr'))
    m=n.new('ShaderNodeMixRGB');m.blend_type='MULTIPLY';m.location=(-490,215);m.inputs[0].default_value=1;m.inputs[1].default_value=(.185,.381,.704,1)
    l.new(en.outputs[0],m.inputs[2])
    # 云层以天空方向采样，叠在黄昏 HDR 光源之上。
    tc=n.new('ShaderNodeTexCoord');tc.location=(-1500,630)
    cloud=n.new('ShaderNodeTexNoise');cloud.location=(-1180,630)
    cloud.noise_dimensions='3D'
    cloud.inputs['Scale'].default_value=6.41
    cloud.inputs['Detail'].default_value=6.33
    cloud.inputs['Roughness'].default_value=.592
    cloud.inputs['Distortion'].default_value=.311
    l.new(tc.outputs['Normal'],cloud.inputs['Vector'])
    ramp=n.new('ShaderNodeValToRGB');ramp.location=(-889,650)
    ramp.color_ramp.elements[0].position=.39
    ramp.color_ramp.elements[0].color=(.009,.02,.063,1)
    ramp.color_ramp.elements[1].position=.688
    ramp.color_ramp.elements[1].color=(.43,.918,1.655,1)
    midpoint=ramp.color_ramp.elements.new(.548)
    midpoint.color=(.086,.217,.364,1)
    l.new(cloud.outputs[0],ramp.inputs[0])
    plus=n.new('ShaderNodeMixRGB');plus.blend_type='ADD';plus.location=(-286,255);plus.inputs[0].default_value=.671
    l.new(m.outputs[0],plus.inputs[1]);l.new(ramp.outputs[0],plus.inputs[2])
    l.new(plus.outputs[0],b.inputs[0]);b.inputs[1].default_value=.05
    s=bpy.data.lights.new('月光','SUN');s.energy=1.41;s.color=(.346,.561,1);s.angle=.096
    sun=obj('月光',s);sun.location=(-45,17,49);aim(sun,(0,0,6))
    aim(lamp((-27,2,40),'568ddb',13121,20,'环境冷光',True),(0,-5,14))
    aim(lamp((16,-21,19),'ff9841',4450,15,'灯海反照',True),(0,-2,11))
    aim(lamp((-17,-22,14),'ffc775',3031,16,'柔光',True),(0,-3,12))
    aim(lamp((0,4,32),'ffc77a',1720,8,'灯亭',True),(0,-2,21))
    z=50
    with batch('NightMoon'):
        m=emit('ffefd2','月面',6.48)
        core.mats['Moon']=m;nodes=m.node_tree.nodes;l=m.node_tree.links
        b=nodes.get("Principled BSDF");im=nodes.new('ShaderNodeTexImage');im.location=(-560,170)
        im.image=bpy.data.images.load(str(MAP/'moon.jpg'))
        l.new(im.outputs[0],b.inputs['Emission Color'])
        with at(T(-30,60,z+4)@Rz(pi/2)):
            ball((0,0,0),3.671,'Moon',72,46)
    # 仅在街和灯山外围加入低密度体积散射
    if 'clear' not in args:
        volume=bpy.data.materials.new('烟岚');volume.use_nodes=True
        nodes=volume.node_tree.nodes;links=volume.node_tree.links
        nodes.remove(nodes.get('Principled BSDF'))
        m=nodes.new('ShaderNodeVolumeScatter')
        m.inputs['Density'].default_value=.00177;m.inputs['Anisotropy'].default_value=.22;m.inputs['Color'].default_value=(.388,.535,.773,1)
        links.new(m.outputs[0],nodes.get('Material Output').inputs['Volume'])
        core.mats['air']=volume
        with batch('Haze'):box((0,-10,28),(168,184,74),'air')
    with batch('Stars'):
        core.mats['StarDust']=emit('c8e5ff','夜星',1.59)
        for j in range(1427):
            a=rand(0,tau)
            s=rand(.074,.894);r=sqrt(1-s*s)
            ball((157*r*sin(a),157*r*cos(a),157*s),rand(.025,.109),'StarDust',4,3)
    with batch('Embers'):
        for _ in range(680):
            x=rand(-31,31);z=abs(rand(-1,25));y=rand(-42,10)
            ball((x,y,z),rand(.006,.029),'Fire0',4,3)
def camera(n,c,t,lens=42,ap=4):
    cam=bpy.data.cameras.new(n);o=obj(n,cam);o.location=c
    aim(o,t);cam.lens=lens;cam.clip_end=330
    cam.dof.use_dof=True;cam.dof.focus_distance=(V(c)-V(t)).length;cam.dof.aperture_fstop=ap
    return o
def cameras():
    import icon_lenses
    group('52 | 机位')
    cs=[camera('正观',(1.4,-91.2,4.16),(0,0,20.61),34.33),camera('侧望',(-35.29,-62.64,16.55),(-.67,-3.34,20.33),22.05),camera('文殊',(-13.2,-24.59,5.771),(-7.35,-10.74,5.299),31.01),camera('龙首',(-.81,-25.448,17.05),(-8.61,-5.317,19.176),44.15),camera('辘轳',(-5.542,22.52,27.581),(0,14.216,23.533),26.418,2.465),camera('普贤',(14.11,-26.18,5.27),(7.8,-11.36,4.80),26.77),camera('纸人',(-13.46,-33.11,24.38),(-22.96,-15,31.14),33.79),camera('御街',(-6.88,-55.74,2.44),(0,-1.645,14.529),24.7),camera('桶口',(-.48,12.359,24.46),(0,14.833,23.398),19.169,2.791)]
    cs.append(camera('木柜',(1.688,9.759,23.786),(-.025,11.826,22.315),26.645,2.861))
    cs.append(camera('拨叉',(3.643,18.319,23.91),(1.041,15.294,23.792),30.7,2.484))
    icon_lenses.add(scene)
    icon_lenses.add(scene,name)
    i=next((int(a.split('=')[-1]) for a in args if a.startswith('cam=')),0)
    scene.camera=cs[i]
    for item in cs:item.data.passepartout_alpha=1
def compositor():
    g=bpy.data.node_groups.new('上元 · 柔光','CompositorNodeTree')
    g.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    nx=g.nodes;link=g.links.new
    view=nx.new('CompositorNodeRLayers');view.location=(-510,100)
    glare=nx.new('CompositorNodeGlare');glare.location=(-110,130)
    glare.inputs['Type'].default_value='Fog Glow'
    glare.inputs['Quality'].default_value='High'
    glare.inputs['Threshold'].default_value=1.172;glare.inputs['Strength'].default_value=.272;glare.inputs['Size'].default_value=.655
    result=nx.new('NodeGroupOutput');result.location=(285,133)
    link(view.outputs[0],glare.inputs[0]);link(glare.outputs[0],result.inputs[0])
    scene.compositing_node_group=g
def settings():
    scene.render.engine='CYCLES'
    prefs=bpy.context.preferences.addons['cycles'].preferences
    try:
        prefs.compute_device_type='METAL';prefs.refresh_devices()
        for d in prefs.devices:d.use=d.type=='METAL'
        scene.cycles.device='GPU'
    except Exception:scene.cycles.device='CPU'
    cycles=scene.cycles
    cycles.samples=next((int(a.split('=')[-1]) for a in args if a.startswith('samples=')),6 if draft else 72)
    cycles.use_denoising=True;cycles.use_adaptive_sampling=True;cycles.adaptive_threshold=.025 if not draft else .087
    cycles.max_bounces=5;cycles.glossy_bounces=3;cycles.diffuse_bounces=2;cycles.volume_bounces=0;cycles.transparent_max_bounces=4
    cycles.sample_clamp_indirect=3.5;cycles.sample_clamp_direct=16
    width=next((int(a.split('=')[-1]) for a in args if a.startswith('w=')),1024 if draft else 3840)
    scene.render.resolution_x=width;scene.render.resolution_y=round(width*9/16)
    scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGB';scene.render.image_settings.color_depth='8'
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'
    scene.view_settings.exposure=-.88
    scene.render.film_transparent=False
    scene.render.filepath=str(ROOT/('data/qa' if draft else 'delivery/stills')/(name+'-'+scene.camera.name+'.png'))
    scene['说明']='观景推演。影片与网页另有机位。场内相机见 52 | 机位。'
    scene['原型']='孟元老《东京梦华录》卷六〈元宵〉'
    scene['工程边界']='形制参照与机关结构推演，不作为原物测绘或施工依据。'
    for sc in bpy.data.screens:
        for a in sc.areas:
            if a.type=='VIEW_3D':
                a.spaces.active.region_3d.view_perspective='CAMERA'
                a.spaces.active.overlay.show_overlays=False
                a.spaces.active.shading.color_type='MATERIAL'
                a.spaces.active.clip_end=600.
core.objects={};core.world=I
open_library('city',True)
library=open_library('kit',False)
core.mats={m.name:m for m in bpy.data.materials}
for m in bpy.data.materials:
    if not m.use_nodes:continue
    m.cycles.emission_sampling='NONE'
    bs=m.node_tree.nodes.get("Principled BSDF")
    if not bs:continue
    if m.name.startswith('paper'):lantern_paper.shade(m)
    if m.name.startswith('window'):bs.inputs['Emission Strength'].default_value=1.664
import eave_nodes
eave_nodes.attach(scene,library,[main,street])
scatter('两廊',street,library)
scene['灯彩实例数']=len(main['lamps'])+len(street['lamps'])
scatter('灯山',main,library)
water()
scene.frame_set(next((int(a.split('=')[-1]) for a in args if a.startswith('frame=')),scene.frame_current))
paving();sky()
cameras();compositor();settings()
if save:
    bpy.ops.file.pack_all()
    for image in bpy.data.images:
        if image.source=='FILE' and image.packed_file:
            short='//textures/'+Path(image.filepath).name
            image.filepath_raw=short
            for embed in image.packed_files:embed.filepath=short
    for o in scene.objects:
        if o.name in ['Haze','Stars','Embers','NightMoon']:
            o.hide_select=True
            if o.name=='Haze':o.display_type='WIRE'
    # 用可读的块名和内置文字说明，便于异机接手
    notes=bpy.data.texts.new('先读我 · 上元灯录')
    notes.write(scene.name+'\n'+scene['原型']+'\n'+scene['工程边界']+'\n\n')
    notes.write('F12 渲染当前帧。机位见 52 ｜ 机位。贴图已打入工程。\n')
    count=sum(o.type=='CAMERA' and bool(o.get('网页定位')) for o in scene.objects)
    notes.write(f'集合 53 共收录 {count} 部近观相机。选中相机，按 Ctrl 与数字键盘 0 切换到该镜头。画意与建议观看帧见自定义属性。\n')
    if scene.get('檐口件数',0):
        notes.write('集合 54 中的原件控制同组瓦当、铺作与风铎的造型，檐口网格上的点记录各件的安装位置。灯体和灯穗共用网格，修改单灯前可先复制网格数据。\n')
    notes.write('按空格预览提水、放水与风动纸人。建议依次查看辘轳第 42 帧、拨叉第 58 帧、桶口第 65 帧、木柜第 85 帧。水束使用绝对形态键，木柜波纹由材质节点驱动。拨叉与倾桶机构为本作推演。')
    render_path=scene.render.filepath
    scene.render.filepath='//stills/'+Path(render_path).name
    bpy.ops.wm.save_as_mainfile(filepath=str(out/(name+'.blend')),compress=True,relative_remap=False)
    scene.render.filepath=render_path
if 'render' in args or draft:
    bpy.ops.render.render(write_still=True)
print('COMPLETE',name,flush=True)

