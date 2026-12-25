"""按原始世界变换放置套作构件。几何节点只实例化原型，所有贴图和网格随文件打包。"""
import bpy,numpy as np
from mathutils import Matrix
from collections import defaultdict
def matrix(row):
    return Matrix([row[:4],row[4:8],row[8:],(0,0,0,1)])
def positions(info):
    for name,bay in info.get('eaves',{}).items():
        origins=list(map(matrix,bay['locations']))
        for kind,pts in bay['joints'].items():
            src=list(map(matrix,pts))
            for origin in origins:
                for frame in src:yield kind,origin@frame
def attach(scene,library,groups):
    slots=defaultdict(list)
    for data in groups:
        for key,pose in positions(data['info']):slots[key].append(pose)
    if not slots:return
    labels={'Lamp':'沿檐灯托','Rafter':'圆椽与飞子','End':'筒瓦与滴水','Gong':'铺作与出昂','Chime':'翘角与垂铎','Kiss':'正脊吻','Crown':'攒尖宝顶','Ridge':'垂脊瓦'}
    col=bpy.data.collections.new('54 | 檐口 · 实例与原件')
    scene.collection.children.link(col)
    for key,poses in slots.items():
        tag=labels[key]
        prototype=bpy.data.objects.new('原件 · '+tag,library['Eave_'+key+'_2'])
        col.objects.link(prototype)
        prototype.hide_render=True;prototype.hide_set(True)
        prototype['构造']='编辑此网格可同步修改同组檐饰。'
        # 外城楼阁的宽高各异，倾斜的瓦件经过非等比缩放后，三个轴不再相互垂直。
        # 把安装点与完整的线性变换分开保存，保留瓦面切向，也允许移动单个安装点。
        frames=np.asarray(poses,dtype=np.float32)
        vertices=frames[:,:3,3].copy()
        frames[:,:3,3]=0
        me=bpy.data.meshes.new('安装点 · '+tag)
        me.from_pydata(vertices.tolist(),[],[])
        a=me.attributes.new('basis','FLOAT4X4','POINT')
        a.data.foreach_set('value',frames.transpose(0,2,1).copy().ravel())
        me.update()
        obj=bpy.data.objects.new('檐口 · '+tag,me);col.objects.link(obj)
        obj['构件数']=len(poses)
        mod=obj.modifiers.new('檐线放样','NODES')
        g=bpy.data.node_groups.new('安放 · '+tag,'GeometryNodeTree')
        mod.node_group=g
        g.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
        g.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
        def node(kind,x,y):
            ob=g.nodes.new(kind);ob.location=(x,y);return ob
        link=g.links.new
        shape=node('NodeGroupInput',-719,390)
        place=node('GeometryNodeInstanceOnPoints',-410,362)
        link(shape.outputs[0],place.inputs['Points'])
        reference=node('GeometryNodeObjectInfo',-691,147)
        reference.inputs['Object'].default_value=prototype
        link(reference.outputs['Geometry'],place.inputs['Instance'])
        basis=node('GeometryNodeInputNamedAttribute',-405,-196)
        basis.data_type='FLOAT4X4';basis.inputs['Name'].default_value='basis'
        position=node('GeometryNodeInstanceTransform',-405,-26)
        multiply=node('FunctionNodeMatrixMultiply',-162,-70)
        link(position.outputs['Transform'],multiply.inputs[0])
        link(basis.outputs['Attribute'],multiply.inputs[1])
        align=node('GeometryNodeSetInstanceTransform',67,362)
        link(place.outputs['Instances'],align.inputs['Instances'])
        link(multiply.outputs[0],align.inputs['Transform'])
        result=node('NodeGroupOutput',321,362)
        link(align.outputs['Instances'],result.inputs[0])
        print('COVER',tag,len(poses),flush=True)
    scene['檐口件数']=sum(map(len,slots.values()))
    scene['屋面数']=sum(sum(len(d['info']['eaves'][r['part']]['locations']) for r in d['info'].get('roofs',[])) for d in groups)

def ceramic(k,bs,nodes,link,image):
    from mesh import palette,srgb
    def node(t,x,y):
        a=nodes.new('ShaderNode'+t);a.location=(x,y);return a
    def op(name,a,b,x,y):
        q=node('Math',x,y);q.operation=name
        for j,v in enumerate((a,b)):
            if isinstance(v,(float,int)):q.inputs[j].default_value=v
            else:link(v,q.inputs[j])
        return q.outputs[0]
    uv=node('TexCoord',-2331,271);coords=uv.outputs['UV']
    scale=node('VectorMath',-2136,617);scale.operation='MULTIPLY';scale.inputs[1].default_value=(.47,.776,1) if k=='kilnBody' else (1.,1.,1.)
    link(coords,scale.inputs[0])
    im=image('fired',-1905,715,False);link(scale.outputs[0],im.inputs[0])
    split=node('SeparateColor',-1581,679)
    link(im.outputs[0],split.inputs[0])
    value=op('ADD',op('MULTIPLY',split.outputs[1],.713,-1398,745),.649,-1211,742)
    slope=split.outputs[0]
    if k=='kilnBody':
        sep=node('SeparateXYZ',-2116,104);link(coords,sep.inputs[0])
        x=op('FRACT',sep.outputs[0],0,-1900,146)
        center=op('ABSOLUTE',op('SUBTRACT',x,.5,-1698,185),0,-1505,184)
        roll=op('GREATER_THAN',center,.281,-1305,155)
        seam=op('FRACT',op('ADD',sep.outputs[1],op('MULTIPLY',roll,.36,-1069,42),-875,15),0,-694,71)
        lut=node('ValToRGB',-483,209);link(seam,lut.inputs[0])
        r=lut.color_ramp;r.interpolation='EASE'
        r.elements[0].color=(.18,.18,.18,1);r.elements[1].color=(.31,.31,.31,1)
        for t,g in [(.035,.32),(.084,1.26),(.16,1.03),(.77,.91),(.953,.774)]:
            pt=r.elements.new(t);pt.color=(g,g,g,1)
        coeff=op('ADD',op('MULTIPLY',roll,.361,-1131,379),.71,-929,435)
        value=op('MULTIPLY',op('MULTIPLY',value,coeff,-724,584),lut.outputs[0],-301,594)
        slope=op('ADD',op('MULTIPLY',slope,.28,-1107,-373),lut.outputs[0],-270,-313)
    tint=node('MixRGB',-158,771);tint.blend_type='MULTIPLY';tint.inputs[0].default_value=1
    tint.inputs[1].default_value=srgb(palette[k][0])
    link(value,tint.inputs[2]);link(tint.outputs[0],bs.inputs['Base Color'])
    bs.location=(242,404)
    bump=node('Bump',-82,-302);bump.inputs['Strength'].default_value=.697
    bump.inputs['Distance'].default_value=.013 if k=='kilnBody' else .0015
    link(slope,bump.inputs['Height']);link(bump.outputs['Normal'],bs.inputs['Normal'])
    bs.inputs['Coat Weight'].default_value=.278;bs.inputs['Coat Roughness'].default_value=.19
    link(op('ADD',op('MULTIPLY',split.outputs[2],.25,-690,-622),.207,-463,-625),bs.inputs['Roughness'])
