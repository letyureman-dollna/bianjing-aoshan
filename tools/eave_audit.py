"""从求值后的 Blender 实例读取安装变换，与网页所用的屋面和构件坐标相乘结果比对。"""
from collections import defaultdict
from pathlib import Path
import json
import bpy
import numpy as np

root=Path(__file__).resolve().parents[1]

def affine(rows):
    frame=np.zeros((len(rows),4,4),dtype=np.float64)
    frame[:,:3,:]=np.asarray(rows).reshape(-1,3,4)
    frame[:,3,3]=1
    return frame

def compare(scenes,tolerance=2.0e-5):
    expected=defaultdict(list)
    for name in scenes:
        data=json.loads((root/'public/models'/(name+'.json')).read_text())
        for bay in data['info'].get('eaves',{}).values():
            bases=affine(bay['locations'])
            for kind,local in bay['joints'].items():
                expected[kind].append((bases[:,None]@affine(local)[None,:]).reshape(-1,4,4))
    parts={}
    for obj in bpy.context.scene.objects:
        if not obj.name.startswith('檐口 · '):continue
        nodes=obj.modifiers[0].node_group.nodes
        original=next(n.inputs['Object'].default_value for n in nodes if n.type=='OBJECT_INFO')
        prefix,kind,lod=original.data.name.split('.')[0].split('_')
        assert prefix=='Eave' and lod=='2' and original.hide_render
        assert kind in expected and obj.name not in parts
        parts[obj.name]=kind
    actual=defaultdict(list)
    for obj in bpy.context.evaluated_depsgraph_get().object_instances:
        if obj.is_instance and obj.parent and obj.parent.name in parts:
            actual[parts[obj.parent.name]].append(tuple(tuple(v) for v in obj.matrix_world))
    assert actual.keys()==expected.keys()
    report={}
    for kind,sets in expected.items():
        target=np.concatenate(sets)
        posed=np.asarray(actual[kind])
        assert target.shape==posed.shape
        difference=np.abs(target-posed)
        offset=float(np.max(difference[:,:3,3]))
        basis=float(np.max(difference[:,:3,:3]))
        # 任意方向的长度和夹角都由线性部分决定。分开比较可找出原点吻合但两端翘起的瓦件。
        affected=np.max(difference,axis=(1,2))>tolerance
        assert not affected.any(), (kind,int(affected.sum()),basis,offset)
        assert np.all(np.linalg.det(posed[:,:3,:3])>0),kind
        report[kind]={'count':len(posed),'offset':offset,'basis':basis}
    return report
