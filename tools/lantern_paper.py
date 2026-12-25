"""纸面以手绘风格画稿、近轴透光与筒身边缘暗部三层着色。"""
import bpy
from mesh import MAP

def shade(mat):
    nodes=mat.node_tree.nodes
    link=mat.node_tree.links.new
    def create(typ,x,y):
        m=nodes.new('ShaderNode'+typ)
        m.location=(x,y)
        return m
    bs=nodes.get('Principled BSDF')
    color=list(bs.inputs['Base Color'].default_value)
    tex=create('TexImage',-1510,610)
    tex.image=bpy.data.images.load(str(MAP/'weaves.webp'),check_existing=True)
    pulp=create('MixRGB',-1240,587)
    pulp.blend_type='MULTIPLY';pulp.inputs[0].default_value=.807
    pulp.inputs[1].default_value=color
    link(tex.outputs[0],pulp.inputs[2]);link(pulp.outputs[0],bs.inputs['Base Color'])
    pos=create('NewGeometry',-1740,95)
    local=create('VectorTransform',-1510,95)
    local.vector_type='POINT';local.convert_from='WORLD';local.convert_to='OBJECT'
    link(pos.outputs['Position'],local.inputs[0])
    z=create('SeparateXYZ',-1250,104)
    link(local.outputs[0],z.inputs[0])
    absolute=create('Math',-1058,92)
    absolute.operation='ABSOLUTE'
    link(z.outputs[2],absolute.inputs[0])
    warm=create('ValToRGB',-836,186)
    ramp=warm.color_ramp;ramp.interpolation='EASE'
    ramp.elements[0].color=(1.87,1.93,1.91,1)
    ramp.elements[1].color=(.32,.149,.083,1)
    h=ramp.elements.new(.504)
    h.color=(1.18,.951,.738,1)
    link(absolute.outputs[0],warm.inputs[0])
    luminous=create('MixRGB',-534,576)
    luminous.blend_type='MULTIPLY';luminous.inputs[0].default_value=1
    link(pulp.outputs[0],luminous.inputs[1]);link(warm.outputs[0],luminous.inputs[2])
    edge=create('LayerWeight',-826,-123)
    edge.inputs['Blend'].default_value=.372
    dark=create('Math',-583,-98)
    dark.operation='MULTIPLY_ADD'
    dark.inputs[1].default_value=-.623;dark.inputs[2].default_value=1.
    link(edge.outputs['Facing'],dark.inputs[0])
    lens=create('MixRGB',-276,591)
    lens.blend_type='MULTIPLY';lens.inputs[0].default_value=1.
    link(luminous.outputs[0],lens.inputs[1]);link(dark.outputs[0],lens.inputs[2])
    link(lens.outputs[0],bs.inputs['Emission Color'])
    bs.inputs['Emission Strength'].default_value=3.741
    noise=create('TexNoise',-1059,-295)
    noise.inputs['Scale'].default_value=104
    noise.inputs['Detail'].default_value=2
    link(local.outputs[0],noise.inputs[0])
    relief=create('Bump',-280,-217)
    relief.inputs['Strength'].default_value=.138;relief.inputs['Distance'].default_value=.003
    link(noise.outputs['Fac'],relief.inputs['Height'])
    link(relief.outputs['Normal'],bs.inputs['Normal'])

    from loom_nodes import textile
    if mat.name.split('.')[0] in ('paperIvory','paperPeacock','paperPink'):
        uv=create('TexCoord',-2018,693)
        shift=create('VectorMath',-1813,634);shift.operation='ADD'
        shift.inputs[1].default_value=(.5,0,0)
        link(uv.outputs['UV'],shift.inputs[0]);link(shift.outputs[0],tex.inputs[0])
    pulp.inputs[0].default_value=.91
    textile(mat,bs)
