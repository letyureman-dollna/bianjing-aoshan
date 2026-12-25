"""以同一张织物数据图控制灯衣内外透光与起伏。画稿单独保留在丝面 UV 中。"""
import bpy
from mesh import MAP
def textile(mat,bs,transmission=None,scale=(1.48,2.17,1),amount=.57,micro=.00158):
    nodes=mat.node_tree.nodes;wire=mat.node_tree.links.new
    def node(ty,x,y):
        s=nodes.new('ShaderNode'+ty);s.location=(x,y)
        return s
    uv=node('TexCoord',-2414,-743)
    size=node('VectorMath',-2204,-735);size.operation='MULTIPLY'
    size.inputs[1].default_value=scale;wire(uv.outputs['UV'],size.inputs[0])
    tex=node('TexImage',-1974,-744)
    tex.image=bpy.data.images.load(str(MAP/'loom.webp'),check_existing=True)
    tex.image.colorspace_settings.name='Non-Color'
    wire(size.outputs[0],tex.inputs[0])
    channels=node('SeparateColor',-1614,-754)
    wire(tex.outputs[0],channels.inputs[0])
    bump=node('Bump',-412,-589)
    bump.inputs['Strength'].default_value=.268
    bump.inputs['Distance'].default_value=micro
    if bs.inputs['Normal'].is_linked:
        wire(bs.inputs['Normal'].links[0].from_socket,bump.inputs['Normal'])
    wire(channels.outputs[0],bump.inputs['Height'])
    wire(bump.outputs['Normal'],bs.inputs['Normal'])
    bs.inputs['Sheen Weight'].default_value=.179
    bs.inputs['Sheen Roughness'].default_value=.542
    layer=node('Math',-1371,-731);layer.operation='MULTIPLY_ADD'
    layer.inputs[1].default_value=amount;layer.inputs[2].default_value=1.-.51*amount
    wire(channels.outputs[1],layer.inputs[0])
    for i,port in enumerate(['Base Color','Emission Color']):
        old=bs.inputs[port]
        tint=node('MixRGB',-253+144*i,904-i*334)
        tint.blend_type='MULTIPLY';tint.inputs[0].default_value=1 if i else .564
        if old.is_linked:wire(old.links[0].from_socket,tint.inputs[1])
        else:tint.inputs[1].default_value=old.default_value
        wire(layer.outputs[0],tint.inputs[2]);wire(tint.outputs[0],old)
    if transmission:
        dye=node('MixRGB',-423,238)
        dye.blend_type='MULTIPLY';dye.inputs[0].default_value=1.
        port=transmission.inputs['Color']
        wire(port.links[0].from_socket,dye.inputs[1])
        wire(layer.outputs[0],dye.inputs[2]);wire(dye.outputs[0],port)
        wire(bump.outputs['Normal'],transmission.inputs['Normal'])
