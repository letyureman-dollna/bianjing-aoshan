"""相同造型和纸色共用一份网格，提灯与坐灯分开装配。"""
import bpy
from lantern_joinery import TINT

def hang(group,library,entry,seated=False):
    x,z,y,r,shape,kind,*_=entry
    prefix='Seat_' if seated else 'Lantern_'
    key=prefix+'%d_%d_3'%(shape,0)
    label=prefix+'%d_%d_3'%(shape,kind)
    variant='灯架'+' · '+label
    m=bpy.data.meshes.get(variant)
    if m is None:
        base=library.get(key) if library is not None else bpy.data.meshes.get(key)
        if not base:
            base=next(me for me in bpy.data.meshes if me.name.startswith('灯架 · '+prefix+str(shape)+'_'))
        m=base.copy()
        m.name=variant
        slots=[i for i,mat in enumerate(m.materials) if mat.name.startswith('paper')]
        assert len(slots)==1
        mat=bpy.data.materials[TINT[kind]]
        m.materials[slots[0]]=mat
    o=bpy.data.objects.new(label,m)
    group.objects.link(o);o.location=(x,-y,z);o.scale=(r,)*3;o.rotation_euler.z=x*.132
    return o
