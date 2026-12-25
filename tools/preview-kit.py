"""在全新的 Blender 场景中读交换文件、核对部件，直接渲染实物预览。"""
import bpy, json, sys, math, hashlib
from pathlib import Path
from mathutils import Vector

root=Path(__file__).resolve().parents[1]
folder=root/'data/qa/validation/exchange'
options=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
draft='draft' in options
def aim(o,target):
    o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
def add_camera(s,pos,target,lens):
    v=bpy.data.cameras.new('Lens')
    v.lens=lens
    v.clip_end=1500
    cam=bpy.data.objects.new('Preview',v)
    s.collection.objects.link(cam)
    cam.location=pos;aim(cam,target);s.camera=cam
def light(s,name,pt,target,power,size,col):
    dat=bpy.data.lights.new(name,'AREA')
    dat.shape='DISK';dat.size=size;dat.energy=power;dat.color=col
    lamp=bpy.data.objects.new(name,dat)
    s.collection.objects.link(lamp);lamp.location=pt;aim(lamp,target)
def scene(m):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.render.fps=24;s.render.fps_base=1
    path=folder/m['file']
    assert hashlib.sha256(path.read_bytes()).hexdigest()==m['sha256']
    bpy.ops.import_scene.gltf(filepath=str(path),merge_vertices=False)
    meshes=[o for o in s.objects if o.type=='MESH']
    assert {o.name for o in meshes}=={p['name'] for p in m['parts']}
    assert all(o.data.vertices and o.data.polygons and o.parent for o in meshes)
    assert sum(o.name.startswith('Lamp_') for o in meshes)==(20 if m['duration'] else 748)
    expected={p['name']:p['triangles'] for p in m['parts']}
    print('triangle check',[(o.name,len(o.data.polygons),expected[o.name]) for o in meshes if len(o.data.polygons)!=expected[o.name]][:22],flush=True)
    assert sum(len(o.data.polygons) for o in meshes)==m['triangles']
    assert not [im for im in bpy.data.images if im.filepath]
    hoist=bool(m['duration'])
    sample=[]
    if hoist:
        for f in [0,72,132,144,159,168,172,177,200,312,384]:
            s.frame_set(f)
            b=s.objects['Bucket']
            sample.append(dict(frame=f,height=b.matrix_world.translation.z,tilt=b.matrix_world.to_quaternion().angle))
        print('motion',sample,flush=True)
        assert min(a['height'] for a in sample)<1.2 and max(a['height'] for a in sample)>23.65
        assert max(a['tilt'] for a in sample)>1.74
        assert abs(sample[0]['height']-sample[-1]['height'])<.01
        s.frame_set(158)
    else:
        s.frame_set(0)
    bounds=[o.matrix_world@Vector(corner) for o in meshes for corner in o.bound_box]
    box=[[fn(p[j] for p in bounds) for j in range(3)] for fn in (min,max)]
    print('Bounds',m['id'],box,flush=True)
    s.world=bpy.data.worlds.new('Studio')
    s.world.use_nodes=True
    bg=s.world.node_tree.nodes.get('Background')
    bg.inputs[0].default_value=(.053,.083,.127,1)
    bg.inputs[1].default_value=1.0
    s.render.engine='CYCLES'
    s.cycles.samples=6 if draft else 48
    s.cycles.use_denoising=True
    s.cycles.max_bounces=4
    s.cycles.diffuse_bounces=2
    s.cycles.glossy_bounces=3
    s.render.resolution_x=960 if draft else 1920
    s.render.resolution_y=640 if draft else 1280
    s.render.resolution_percentage=100
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGB'
    s.render.use_file_extension=True
    s.render.threads_mode='FIXED';s.render.threads=8
    s.view_settings.view_transform='AgX'
    s.view_settings.look='AgX - Medium High Contrast'
    s.view_settings.exposure=-.45
    s.render.use_stamp=False
    if hoist:
        target=(0,-1,23.6)
        add_camera(s,(8.6,14,28.7),target,51)
        light(s,'Key',(-8,5,35),target,6700,6,(1,.82,.60))
        light(s,'Edge',(1,-8,27),target,4500,5,(1,.68,.40))
        light(s,'Fill',(8,5,23.5),target,1750,6,(.70,.86,1))
    else:
        target=(0,0,16.3)
        add_camera(s,(33,-128,61),target,56)
        light(s,'Key',(-38,-44,64),target,81000,24,(1,.875,.72))
        light(s,'Edge',(8,28,49),target,69000,24,(1,.83,.67))
        light(s,'Fill',(32,-27,27),target,14000,25,(.65,.78,1))
        bpy.ops.mesh.primitive_plane_add(size=15000,location=(0,0,-.035))
        ground=bpy.data.materials.new('Studio floor');ground.diffuse_color=(.036,.064,.10,1)
        ground.use_nodes=True
        ground.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.036,.064,.10,1)
        ground.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.77
        bpy.context.object.data.materials.append(ground)
    name=m['id']+('-draft' if draft else '')
    s.render.filepath=str(folder/(name+'.png'))
    bpy.ops.render.render(write_still=True)
    return dict(file=m['file'],sha256=m['sha256'],bounds=box,triangles=m['triangles'],objects=len(meshes),motion=sample,blender=bpy.app.version_string)
models=json.loads((folder/'parts.json').read_text())['models']
report=[scene(m) for m in models]
(folder/('blend-draft.json' if draft else 'blend-proof.json')).write_text(json.dumps(report,indent=2)+'\n')
