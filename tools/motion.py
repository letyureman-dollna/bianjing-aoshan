"""将同源运动采样为 Blender 原生关键帧与绝对形态键。打开成品无需启用脚本。"""
from mesh import *
import mesh as core
from mathutils import Quaternion
root=DATA/'motion'

def link_mesh(tag,vertices,faces,mat):
    data=bpy.data.meshes.new(tag)
    data.from_pydata(vertices,[],faces)
    data.materials.append(mat)
    data.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype=bool))
    obj=bpy.data.objects.new(tag,data);core.col.objects.link(obj)
    return obj

def morph(o,frames,step):
    basis=o.shape_key_add(name='起点')
    k=o.data.shape_keys
    k.use_relative=False
    basis.interpolation='KEY_LINEAR'
    for i,xyz in enumerate(frames[1:]):
        shape=o.shape_key_add(name='时刻 '+str(1+(i+1)*step).zfill(3),from_mix=False)
        shape.interpolation='KEY_LINEAR'
        shape.data.foreach_set('co',np.ascontiguousarray(xyz,dtype=np.float32).reshape(-1))
    first=k.key_blocks[0].frame
    last=k.key_blocks[-1].frame
    for i,b in enumerate(k.key_blocks):
        k.eval_time=b.frame
        k.keyframe_insert('eval_time',frame=1+i*step)
    k.eval_time=first

def jets(flow,step,count):
    core.new_collection('44 | 飞泉与水花 · 形态键')
    material=core.mats['cascade'];foam=core.mats['foam']
    # 使用实时端导出的断面数，按出流时刻保留关阀后的尾水。
    n=6
    data=np.fromfile(root/'jets.f32',dtype=np.float32).reshape((-1,10,n*count,3))
    faces=[]
    for i in range(count-1):
        for j in range(n):
            a=i*n+j;b=i*n+(j+1)%n
            faces.append((a,b,b+n,a+n))
    rng=np.random.default_rng(315)
    dirs=np.array([[1,0,0],[0,1,0],[-1,0,0],[0,-1,0],[0,0,1.39],[0,0,-1.39]],dtype=np.float32)
    faces_drop=[(j,(j+1)%4,4) for j in range(4)]+[((j+1)%4,j,5) for j in range(4)]
    n_steps=36
    allspray=[]
    for j in range(10):
        segment=data[:,j]
        o=link_mesh(('文殊' if j<5 else '普贤')+'·水线 '+str(j%5+1),segment[0].tolist(),faces,material)
        morph(o,segment,step)
        ends=segment[:,-6:].mean(axis=1)
        valve=np.clip(np.linalg.norm(segment[:,-1]-ends,axis=1)/.021,0,1)
        t=np.arange(len(segment))[:,None]*step/24
        base=rng.random((1,n_steps));ang=rng.random((1,n_steps))*tau
        phase=(base+t*rng.uniform(.67,1.61,(1,n_steps)))%1
        spread=rng.uniform(.17,.668,(1,n_steps))*phase
        lift=4*phase*(1-phase)*rng.uniform(.035,.384,(1,n_steps))+.022
        xyz=np.stack([spread*np.cos(ang),spread*np.sin(ang),lift],axis=-1)
        radius=rng.uniform(.008,.024,(1,n_steps,1,1))*valve[:,None,None,None]
        position=ends[:,None,None,:]+xyz[:,:,None,:]+radius*dirs[None,None,:,:]
        allspray.append(position)
        # 发丝状水束旁少量离散水珠，依据当下水束的三维位置逐帧采样。
        centers=segment.reshape(len(data),count,6,3).mean(axis=2)
        radii=np.linalg.norm(segment.reshape(len(data),count,6,3)[:,:,0,:]-centers,axis=-1)
        for m in range(2):
            progress=(rng.random((1,n_steps))+t*rng.uniform(.55,.86,(1,n_steps)))%1
            u=progress*(count-1.0001);index=u.astype(int);frac=(u-index)[...,None]
            t_index=np.arange(len(data))[:,None]
            path=centers[t_index,index]*(1-frac)+centers[t_index,index+1]*frac
            phase=rng.uniform(0,tau,(1,n_steps))
            spread=(.025+rng.uniform(.03,.125,(1,n_steps))*progress**1.4)*np.sin(progress*np.pi)**.35
            path[:,:,0]+=spread*np.sin(phase)
            path[:,:,1]+=spread*np.cos(phase)
            radius=rng.uniform(.004,.015,(1,n_steps))*np.clip(radii[t_index,index]/.02,0,1)
            allspray.append(path[:,:,None,:]+radius[:,:,None,None]*dirs[None,None,:,:])
    pts=np.concatenate(allspray,axis=1).reshape((len(data),-1,3))
    F=[tuple(i*6+p for p in f) for i in range(n_steps*10*3) for f in faces_drop]
    cloud=link_mesh('水沫',pts[0].tolist(),F,foam)
    morph(cloud,pts,step)

def moving(name,scene):
    d=json.loads((root/(name+'.json')).read_text())
    scene.frame_start=1;scene.frame_end=d['frames']-1;scene.render.fps=d['fps']
    if name=='song':
        with batch('StandingRope'):
            from icon_forms import shell
            rings=[]
            for k in range(1081):
                z=k/1080-.5
                rings.append([(.044*(1+.111*cos(3*a))*cos(a),.044*(1+.111*cos(3*a))*sin(a),z)
                              for a in (tau*i/21 for i in range(21))])
            shell(rings,'twine',uvbox(0,0,1,16))
        rope=bpy.data.objects['StandingRope']
        twist=rope.modifiers.new('绳股随提梁收放','SIMPLE_DEFORM')
        twist.deform_method='TWIST'
        twist.deform_axis='Z'
        # 局部原点放在系结端，绳长变化时下端的捻角保持不变。
        origin=bpy.data.objects.new('提绳下端',None)
        core.col.objects.link(origin)
        origin.parent=rope;origin.location.z=-.5
        origin.empty_display_size=.02;origin.hide_render=True
        twist.origin=origin
        for j,transform in enumerate(d['skeleton']['StandingRope']):
            twist.angle=transform[9]*25.97
            twist.keyframe_insert('angle',frame=j*d['step']+1)
        bpy.data.objects['BucketWater'].hide_render=True
        bpy.data.objects['BucketWater'].hide_viewport=True
        count=sum(w['vertices'] for w in d['wet'])
        feed=np.fromfile(root/'feed.f32',dtype=np.float32).reshape((-1,count,3))
        offset=0
        for w in d['wet']:
            seg=feed[:,offset:offset+w['vertices']]
            faces=np.array(w['indices']).reshape((-1,3)).tolist()
            obj=link_mesh(w['name'],seg[0].tolist(),faces,core.mats['foam' if w['name']=='槽中飞沫' else 'cascade'])
            morph(obj,seg,d['step'])
            offset+=w['vertices']
        jets(d,d['step'],d.get('jetSections',38))
    for tag,track in d.get('waves',{}).items():
        keys=bpy.data.objects[tag].data.shape_keys.key_blocks
        for i,values in enumerate(track):
            for k,v in zip(('Swell','Lag'),values):
                keys[k].value=v
                keys[k].keyframe_insert('value',frame=1+i*d['step'])
    for tag,frames in d['skeleton'].items():
        item=bpy.data.objects[tag]
        item.rotation_mode='QUATERNION'
        props=['location','rotation_quaternion','scale']
        a=np.array(frames)
        tracks=[p for p,i,j in zip(props,(0,3,7),(3,7,10)) if np.ptp(a[:,i:j],axis=0).max()>.000004]
        for index,values in enumerate(frames):
            item.location=values[:3]
            item.rotation_quaternion=Quaternion(values[3:7])
            item.scale=values[7:10]
            k=1+index*d['step']
            for prop in tracks:item.keyframe_insert(data_path=prop,frame=k)
    for frame,text in [(1,'指间飞泉'),(48,'提至槽口'),(65,'倒水入槽'),(133,'止水'),(235,'复流')]:
        scene.timeline_markers.new(text,frame=frame)
    scene.frame_set(1)

