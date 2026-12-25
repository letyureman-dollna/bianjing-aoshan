"""从磁盘重新打开 Blender 成品，检查依赖、关键帧与形态键的实际输出。"""
import bpy,json,sys
import numpy as np
from collections import Counter
from mathutils import Vector as Vec
from math import tan,radians
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'tools'))
import eave_audit
keys=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['song']
qa=root/'data/qa/validation'
qa.mkdir(exist_ok=True,parents=True)
transferred='--transfer' in keys
if transferred:
    keys.remove('--transfer')
    if not keys:keys=['song']
assert keys==['song']
load=qa/'transfer' if transferred else root
out={}
def craft(scene,name,images):
    specs=json.loads((root/'art/cinema/craft.json').read_text())
    cameras={o.get('网页定位'):o for o in scene.objects if o.type=='CAMERA' and o.get('网页定位')}
    selected=specs+json.loads((root/'art/cinema/closeups.json').read_text())
    assert set(cameras)=={v['id'] for v in selected}
    assert selected
    def bp(p):return Vec((p[0],-p[2],p[1]))
    for v in selected:
        cam=cameras[v['id']]
        assert cam.get('画意')==v['caption'] and cam.get('观看帧')==v['frame']
        assert abs(cam.data.lens-36/(2*tan(radians(v['fov'])*.5)*16/9))<1.e-4
        assert abs(cam.data.dof.focus_distance-(bp(v['look'])-bp(v['eye'])).length-v.get('shift',0))<1.e-4
        goal=bp(v['eye'])
        assert (cam.location-goal).length<.0001,(v['id'],cam.location,goal)
        direct=(bp(v['look'])-bp(v['eye'])).normalized()
        assert (cam.rotation_euler.to_matrix()@Vec((0,0,-1))).dot(direct)>.99999
    scenes=['song','city']
    expected=Counter();roofs=0;pieces=0;lamparrays=Counter()
    for which in scenes:
        data=json.loads((root/('public/models/'+which+'.json')).read_text())
        info=data['info']
        skip=set(info.get('sconces',[]))|set(info.get('crestFlames',[]))
        for i in skip:lamparrays[('wick',data['points'][i][4])]+=1
        for section in info.get('eaves',{}).values():
            pieces+=len(section['locations'])*sum(map(len,section['joints'].values()))
        for roof in info.get('roofs',[]):roofs+=len(info['eaves'][roof['part']]['locations'])
        seats=set(info.get('seated',[]))
        for i,(x,z,y,r,style,kind,*_) in enumerate(data['lamps']):
            label=('Seat_' if i in seats else 'Lantern_')+str(style)+'_'+str(kind)+'_3'
            expected[(label,x,-y,z,r)]+=1
    actors=[o for o in scene.objects if o.name.startswith(('Lantern_','Seat_'))]
    assert len(actors)==sum(expected.values())==scene.get('灯彩实例数'),name
    colors=['Red','Ivory','Orange','Peacock','White','Pink']
    # 三维文件用单精度坐标。逐项核对名称、共用网格、色号和四位小数的原始位置。
    def identity(o):return (o.name.split('.')[0],*map(lambda x:round(x,4),o.location),round(o.scale.x,4))
    assert Counter(map(identity,actors))==expected,name
    for m in {o.data for o in actors}:
        color=colors[int(m.name.split('_')[-2])]
        assert any(mat.name=='paper'+color for mat in m.materials),m.name
    assert pieces==scene.get('檐口件数',0) and roofs==scene.get('屋面数',0)
    arrays=[o for o in scene.objects if o.name.startswith('檐口 · ')]
    assert sum(len(m.data.vertices) for m in arrays)==pieces
    assert all(o.modifiers[0].type=='NODES' and o.modifiers[0].node_group for o in arrays)
    alignment=eave_audit.compare(scenes)
    assert sum(row['count'] for row in alignment.values())==pieces
    counts=Counter()
    for ob in scene.objects:
        if not ob.name.startswith('列灯 · '):continue
        form=ob['灯型'];n=ob['数量']
        assert len(ob.data.vertices)==n and n>0
        kind=ob.modifiers[0]
        assert kind.type=='NODES' and kind.node_group
        ref=next(node.inputs['Object'].default_value for node in kind.node_group.nodes if node.type=='OBJECT_INFO')
        assert ref.hide_render and len(ref.data.polygons)>0 and ref.data.materials[:]
        for attr in ('size','angle'):
            values=np.empty(3*n,dtype=np.float32)
            ob.data.attributes[attr].data.foreach_get('vector',values)
            assert np.isfinite(values).all() and (attr!='size' or values.min()>0)
        if form in ('cup','glass','stay','wick'):counts[(form,ob['色号'])]+=n
    assert counts==lamparrays,(name,counts,lamparrays)
    files={Path(i.filepath).name for i in images}
    assert 'loom.webp' in files and (not roofs or 'fired.webp' in files),(name,files)
    series={form:sum(n for (kind,_),n in counts.items() if form==kind) for form in ('cup','stay','glass','wick')}
    return dict(lenses=len(selected),roofs=roofs,placements=pieces,lamps=len(actors),seated=sum(o.name.startswith('Seat_') for o in actors),lampMeshes=len({o.data for o in actors}),series=series,alignment=alignment)
def check(name):
    filepath=load/'delivery'/(name+'.blend')
    bpy.ops.wm.open_mainfile(filepath=str(filepath),use_scripts=False)
    sc=bpy.context.scene
    images=[i for i in bpy.data.images if i.source=='FILE']
    refs=[i.name for i in images if not i.packed_file or not i.packed_file.size]
    assert not refs,(name,refs)
    assert all(min(i.size)>0 for i in images)
    assert len(bpy.data.libraries)==0
    assert sc.render.filepath.startswith('//'),sc.render.filepath
    assert sc.camera in list(sc.objects) and sc.compositing_node_group and sc.render.resolution_x==3840
    report={'name':sc.name,'file':filepath.name,'bytes':filepath.stat().st_size,'packed':len(images),'missing':refs,'external_libraries':len(bpy.data.libraries),'objects':len(sc.objects),'cameras':[o.name for o in sc.objects if o.type=='CAMERA'],'active_camera':sc.camera.name,'res':[sc.render.resolution_x,sc.render.resolution_y],'frames':[sc.frame_start,sc.frame_end],'fps':sc.render.fps,'render_path':sc.render.filepath}
    # 侧望在廊顶取景，向下看见两池和三门，避开御街悬灯。
    side=sc.objects['侧望']
    assert (side.location-Vec((-35.29,-62.64,16.55))).length<1.e-4
    assert abs(side.data.lens-22.05)<1.e-4
    direction=Vec((-.67,-3.34,20.33))-side.location
    assert (side.rotation_euler.to_matrix()@Vec((0,0,-1))).dot(direction.normalized())>.99999
    assert abs(side.data.dof.focus_distance-direction.length)<1.e-4
    report['sideView']=dict(eye=list(side.location),lens=side.data.lens,focus=side.data.dof.focus_distance)
    report['craft']=craft(sc,name,images)
    def at(f):
        sc.frame_set(f)
        return bpy.context.evaluated_depsgraph_get()
    def vertices(o,dep):
        me=o.evaluated_get(dep).data
        pos=np.zeros(len(me.vertices)*3,dtype=np.float32)
        me.vertices.foreach_get('co',pos)
        return pos.reshape((-1,3))
    if name=='song':
        motion=json.loads((root/'data/assets/motion'/(name+'.json')).read_text())
        active=motion['skeleton']
        track=[]
        for f in (1,43,65,103,171,223,269,357,383):
            dep=at(f)
            for n,values in active.items():
                obj=sc.objects[n].evaluated_get(dep)
                v=values[(f-1)//motion['step']]
                error=max(np.max(np.abs(np.array(obj.location)-v[0:3])),np.max(np.abs(np.array(obj.scale)-v[7:])),abs(1-abs(np.dot(obj.rotation_quaternion,v[3:7]))))
                track.append(error)
        report['channels']=len(active);report['max_transform_error']=float(max(track))
        assert max(track)<.0001,max(track)
    if name=='song':
        sections=motion.get('jetSections',38)
        ref=np.fromfile(root/'data/assets/motion/jets.f32',dtype=np.float32).reshape((-1,10,sections*6,3))
        errors=[];state=[]
        for f in [1,61,93,163,189,289,347,383]:
            dep=at(f)
            pos=[vertices(sc.objects[('文殊' if i<5 else '普贤')+'·水线 '+str(i%5+1)],dep) for i in range(10)]
            err=np.max(np.abs(np.array(pos)-ref[(f-1)//motion['step']]))
            errors.append(float(err))
            frame=np.stack(pos).reshape((10,sections,6,3))
            radius=np.linalg.norm(frame-frame.mean(axis=2,keepdims=True),axis=-1)
            state.append([f,round(float(radius.mean()),6)])
        report['jet_shape_error']=max(errors);report['mean_radius_by_frame']=state
        print('WATER',errors,state,flush=True)
        # 断面随速度变化。按每股模型流量检查完整开启时的喷口，停阀后逐段归零。
        q=json.loads((root/'data/qa/kinematics.json').read_text())['song']['budget']['oneFlow']
        opened=[i for i,r in state if i in (1,61,93,289,347,383)]
        for f in opened:
            dep=at(f)
            noz=np.array([vertices(sc.objects[('文殊' if i<5 else '普贤')+'·水线 '+str(i%5+1)],dep)[:6] for i in range(10)])
            radius=np.linalg.norm(noz-noz.mean(axis=1,keepdims=True),axis=2).mean(axis=1)
            speed=q/(np.pi*radius**2)
            assert np.all((speed>1.39)&(speed<12)),(f,speed)
        assert max(errors)<1e-4 and all(r>.01 for i,r in state if i in opened) and dict(state)[189]<1e-4
        wet=motion['wet']
        feed=np.fromfile(root/'data/assets/motion/feed.f32',dtype=np.float32).reshape((-1,sum(q['vertices'] for q in wet),3))
        diff={q['name']:0 for q in wet}
        # 提桶、倾水、槽口和飞沫都从重新加载的文件求值。
        verify_frames=[1,43,53,57,61,63,65,69,71,73,77,81,95,173,285,383]
        for f in verify_frames:
            dep=at(f)
            offset=0
            for q in wet:
                tag=q['name']
                ob=sc.objects[tag]
                assert not ob.hide_render and not ob.hide_viewport
                assert len(ob.data.shape_keys.key_blocks)==len(feed)
                actual=vertices(ob,dep)
                planned=feed[(f-1)//motion['step'],offset:offset+q['vertices']]
                diff[tag]=max(diff[tag],float(np.abs(actual-planned).max()))
                offset+=q['vertices']
        assert max(diff.values())<1e-4,diff
        assert sc.objects['BucketWater'].hide_render and sc.objects['BucketWater'].hide_viewport
        report['water_feed_errors']=diff
        report['water_feed_frames']=verify_frames
        report['absolute_morphs']=len([k for k in bpy.data.shape_keys if not k.use_relative])
        assert report['absolute_morphs']>=11+len(wet)
        from mathutils import Vector,Quaternion
        assert motion['step']==1 and {'木柜','拨叉'}<=set(report['cameras'])
        wet_mats={k:sc.objects[k].data.materials[0] for k in ('CisternWater','入柜水花','槽中行水','桶中水面')}
        assert len(set(wet_mats.values()))==4
        assert all(mat.use_nodes and mat.node_tree.animation_data for mat in wet_mats.values())
        assert all(abs(mat.node_tree.nodes.get('Principled BSDF').inputs['IOR'].default_value-1.333)<1e-5 for mat in wet_mats.values())
        report['wet_materials']={k:m.name for k,m in wet_mats.items()}
        data=json.loads((root/'public/models/song.json').read_text())['info']['winch']
        def bp(p):return Vector((p[0],-p[2],p[1]))
        errors=[];payout=[];match=[]
        waves=motion['waves']
        assert set(waves)=={f'SleeveWind_{i}' for i in range(16)}
        wave_error=0
        for idx in range(1,386):
            dep=at(idx)
            get=lambda n:sc.objects[n].evaluated_get(dep)
            for tag,frames in waves.items():
                keys=get(tag).data.shape_keys.key_blocks
                wave_error=max(wave_error,*(abs(keys[n].value-v) for n,v in zip(('Swell','Lag'),frames[idx-1])))
            if idx==385:break
            pivot=get('BucketFork').matrix_world
            bucket=get('Bucket').matrix_world
            handle=get('Bail').matrix_world@Vector((0,0,data['bow']))
            planned=motion['skeleton']['Windlass'][idx-1]
            payout.append(abs(get('StandingRope').scale.z+handle.z-data['axle'][1]))
            match.append(1.-abs(get('Windlass').rotation_quaternion.dot(Quaternion(planned[3:7]))))
            if (bp(data['hinge'])-bucket.translation).length<.299 and 46<=idx<=87:
                a=bucket@bp(data['journal'])
                b=bucket@(bp(data['journal'])+bp(data['driver']))
                errors.append(max((a-pivot.translation).length,(b-pivot@bp(data['driver'])).length))
        report['hoist']={'frames':384,'engaged':len(errors),'max_joint_error':max(errors),'max_rope_error':max(payout),'max_drum_error':max(map(abs,match))}
        print('HOIST',report['hoist'])
        assert wave_error<.00001,wave_error
        report['streamers']={'count':len(waves),'keys':2,'sampled':385,'error':wave_error}
        assert len(errors)>=39 and max(errors+payout+list(map(abs,match)))<.00002
    return report
for name in keys:
    out[name]=check(name)
    print('VERIFIED',out[name],flush=True)
    if transferred:
        source=json.loads((qa/('blend-'+name+'.json')).read_text())
        assert {k:v for k,v in out[name].items() if k!='bytes'}=={k:v for k,v in source.items() if k!='bytes'},name
        continue
    (qa/('blend-'+name+'.json')).write_text(json.dumps(out[name],ensure_ascii=False,indent=2))
if transferred:
    import shutil,hashlib
    shutil.copytree(root/'public/textures',load/'public/textures',dirs_exist_ok=True)
    checks={}
    for part in sorted((load/'art/blender').glob('*-parts.blend')):
        bpy.ops.wm.open_mainfile(filepath=str(part),use_scripts=False)
        assert not bpy.data.libraries
        images=[i for i in bpy.data.images if i.source=='FILE']
        assert images and len(bpy.context.scene.objects)>0
        for i in images:
            file=Path(bpy.path.abspath(i.filepath)).resolve()
            assert i.packed_file or (i.filepath.startswith('//') and file.is_file() and file.is_relative_to(load) and min(i.size)>0),i.filepath
        checks[part.name]=dict(size=part.stat().st_size,packed=sum(bool(i.packed_file) for i in images),textures=len(images),objects=len(bpy.context.scene.objects))
        print('PART',part.name,checks[part.name],flush=True)
    assert set(checks)=={'kit-parts.blend','song-parts.blend','city-parts.blend'}
    record={}
    for folder in ['delivery','art/blender']:
        for f in (load/folder).glob('*.blend'):
            d=json.loads(f.with_suffix('.json').read_text())
            assert hashlib.sha256(f.read_bytes()).hexdigest()==d['copy']
            assert hashlib.sha256((root/d['file']).read_bytes()).hexdigest()==d['original']
            record[d['file']]=d['copy']
    assert len(record)==4
    (qa/'transfer-check.json').write_text(json.dumps(dict(parts=checks,projects=out,sha256=record),ensure_ascii=False,indent=2))
    print('PACKED',len(checks),len(out),flush=True)

