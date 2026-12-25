"""由独立白模生成同一水平比例的正投影。只读 GLB，不加载或改写母版。"""
import bpy, math, json, hashlib
import numpy as np
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
src=root/'delivery/模型'
out=root/'data/qa/validation/exchange/projections'
out.mkdir(exist_ok=True,parents=True)
meta=next(m for m in json.loads((src/'parts.json').read_text())['models'] if m['id']=='Aoshan-White')
path=src/meta['file']
assert hashlib.sha256(path.read_bytes()).hexdigest()==meta['sha256']
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
bpy.ops.import_scene.gltf(filepath=str(path),merge_vertices=False)
s.frame_set(0)
bpy.context.view_layer.update()
meshes={o.name:o for o in s.objects if o.type=='MESH'}
assert set(meshes)==set(m['name'] for m in meta['parts'])
# 在 Blender 世界坐标下以顶点实测。分别统计包含与排除街前围栏和后加支撑时的外包尺寸。
boxes={}
for tag,o in meshes.items():
    v=o.data.vertices
    buf=np.empty(len(v)*3,dtype=np.float32)
    v.foreach_get('co',buf)
    M=np.array(o.matrix_world)
    p=buf.reshape((-1,3))@M[:3,:3].T+M[:3,3]
    boxes[tag]=[p.min(axis=0),p.max(axis=0)]
def limits(names):
    q=np.array([boxes[i] for i in names])
    a=q[:,0].min(axis=0);b=q[:,1].max(axis=0)
    return dict(lo=a.round(5).tolist(),hi=b.round(5).tolist(),size=(b-a).round(5).tolist())
data=dict(sha256=meta['sha256'],coordinates='Blender X, Y, Z = glTF X, −Z, Y',unit='m',all=limits(meshes),
    core=limits(k for k in meshes if not k.startswith(('Fence_','SideRig_'))),
    groups={g['folder']:limits(k['name'] for k in meta['parts'] if k['folder']==g['folder']) for g in meta['groups']},views={})
print('包围范围',data,flush=True)
s.world=bpy.data.worlds.new('Opal')
s.world.use_nodes=True
bg=s.world.node_tree.nodes.get('Background')
bg.inputs[0].default_value=(.13,.17,.235,1)
bg.inputs[1].default_value=1.1
s.render.engine='CYCLES'
s.cycles.samples=18
s.cycles.use_denoising=True
s.cycles.max_bounces=3
s.cycles.diffuse_bounces=2
s.cycles.glossy_bounces=2
s.render.film_transparent=True
s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGBA'
s.render.use_stamp=False
s.render.threads_mode='FIXED';s.render.threads=8
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
s.view_settings.exposure=-.08
def light(name,pt,target,power,size,color):
    dat=bpy.data.lights.new(name,'AREA')
    dat.shape='DISK';dat.size=size;dat.energy=power;dat.color=color
    lamp=bpy.data.objects.new(name,dat)
    s.collection.objects.link(lamp);lamp.location=pt
    lamp.rotation_euler=(Vector(target)-lamp.location).to_track_quat('-Z','Y').to_euler()
light('Northwest',(-38,-44,64),(0,0,13),82000,19,(1,.865,.70))
light('Edge',(8,28,49),(0,0,19),53000,21,(.83,.87,1))
light('East',(32,-27,27),(0,0,18),13000,25,(.65,.78,1))
cam=bpy.data.cameras.new('Survey')
cam.type='ORTHO';cam.clip_end=1000;cam.ortho_scale=72
obj=bpy.data.objects.new('Survey',cam)
s.collection.objects.link(obj);s.camera=obj
for name,pos,degree,height,span in [
        ('elevation',(0,-175,19),90,44,[41,-3]),
        ('plan',(0,-10,165),0,62,[21,-41])]:
    obj.location=pos;obj.rotation_euler=(math.radians(degree),0,0)
    s.render.resolution_x=2160;s.render.resolution_y=30*height
    s.render.filepath=str(out/(name+'.png'))
    data['views'][name]=dict(pixels=[2160,30*height],x=[-36,36],vertical=span,axis='Z' if degree else 'Y')
    bpy.ops.render.render(write_still=True)
(out/'scale.json').write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
