"""浅色掠射光检查局部轮廓与接缝。全景灯下的终图由实际汴京工程渲染。"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from icon_face import Visage
from icon_forms import *
args=sys.argv[sys.argv.index('--')+1:]
def option(k,a):return next((s.split('=',1)[1] for s in args if s.startswith(k+'=')),a)
mode=args[0];s=int(option('s','-1'))
core.init(248)
scene=bpy.context.scene
target=(0,0,.168);size=2.16
if mode=='claw':
    from dragon_claws import foot
    with batch('Hand'):foot(s,0,False)
    target=(0,-1.44,-1.229);size=3.86
elif mode=='crest':
    from dragon import dragon
    dragon(s)
    c0=[float(v) for v in option('center','-10.6,-5.55,17.63').split(',')]
    target=tuple(c0);size=float(option('size','17'))
elif mode=='dragon':
    from dragon_mask import mask
    with batch('Head'):mask(s,'base' in args)
    target=(0,-.56,.24);size=6.591
    if 'close' in args:target=(0,-1.067,.277);size=4.512
    if 'eye' in args:target=(-.766,-1.174,.648);size=1.964
    if 'wide' in args:target=(0,-.288,.179);size=8.56
elif mode=='crowd':
    import carved_people as cast
    ids=[int(a) for a in option('ids','0,1,2,3').split(',')]
    for j,i in enumerate(ids):
        with batch('Guest_'+str(i)):
            with at(T((j-(len(ids)-1)*.5)*1.344,0,0)):
                if 'actors' in args:cast.actor(i,'far' not in args)
                elif 'face' in args:cast.face(i,i%2,'street')
                else:cast.street(i,'far' not in args,'stage' in args)
    target=(0,0,.937);size=1.344*len(ids)
    if 'face' in args:target=(0,0,.018);size=.56
elif mode=='face':
    with batch('Face'):
        Visage(s).make()
        if 'crown' in args:
            from icon_crown import headdress
            headdress(s)
            target=(0,0,.371);size=2.31
elif mode in ('icon','hand','dress'):
    import icon_carving
    icon_carving.sculpt(s,'L' if s<0 else 'R')
    target=(0,-.155,1.644);size=5.56
    if mode=='hand':target=(-s*1.507,-1.566,1.512);size=1.271
    if mode=='dress':target=(0,-.531,1.12);size=3.222
elif mode in ('lion','ivory'):
    import icons
    with batch(mode):
        if mode=='lion':icons.lion()
        else:icons.elephant()
        icons.saddle(mode=='lion')
    target=(0,-.668,1.77);size=4.614
    if 'head' in args:target=(0,-2.043,2.383);size=3.412
elif mode=='kite':
    from aerial import effigy
    i=int(option('role','0'))
    with batch('Paper'):
        effigy((-1,1)[int(i>=8)],i%8//2,(-1,1)[i%2])
    target=(0,-.091,-1.45);size=3.41
if not (MAP/'kasaya.webp').exists():
    for name in ('kasaya','floss','kitePaint'):
        core.palette[name]=core.palette[name][:4]+('weaves',)
core.bind()
for m in bpy.data.meshes:print(m.name,len(m.vertices),len(m.loop_triangles),'tris',flush=True)
scene.world=bpy.data.worlds.new('Dark')
scene.world.use_nodes=True
scene.world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.048,.077,.103,1.)
def place(name,data,c,aim=True):
    o=bpy.data.objects.new(name,data)
    scene.collection.objects.link(o);o.location=c
    if aim:o.rotation_euler=(V(target)-V(c)).to_track_quat('-Z','Y').to_euler()
    return o
for j,(pos,en,col,r) in enumerate([((-3.42,-4.13,3.25),927,'ffdfbb',3.5),((3,-4,.433),344,'ffe4db',3.89),((1.2,1.973,1.431),905,'ffbe79',1.86),((-2.91,1.047,.973),487,'85ceff',1.304)]):
    l=bpy.data.lights.new('柔光','AREA');l.shape='DISK';l.size=r;l.energy=en;l.color=srgb(col)[:3]
    place(str(j),l,V(target)+V(pos))
cam=bpy.data.cameras.new('proof')
alpha=radians(float(option('az','14')))
distance=5*size
offset=float(option('elev','.015'))
scene.camera=place('局部',cam,V(target)+distance*V((sin(alpha),-cos(alpha),offset)))
cam.type='ORTHO';cam.ortho_scale=size*float(option('zoom','1'))
w=int(option('w','800'))
scene.render.resolution_x=w;scene.render.resolution_y=int(w*float(option('aspect','1')))
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.render.engine='CYCLES';c=scene.cycles
c.samples=int(option('samples','10'));c.max_bounces=4;c.use_denoising=True
scene.render.threads_mode='FIXED';scene.render.threads=6
if 'gpu' in args:
    pref=bpy.context.preferences.addons['cycles'].preferences
    pref.compute_device_type='METAL';pref.refresh_devices()
    for d in pref.devices:d.use=d.type=='METAL'
    c.device='GPU'
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
scene.view_settings.exposure=float(option('ev','-.528'))
scene.render.filepath=str(ROOT/'data/qa/icon-review'/(option('name',mode)+'.png'))
bpy.ops.render.render(write_still=True)
