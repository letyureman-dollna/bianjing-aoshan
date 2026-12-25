"""灯阵小盏按同一组车旋截面放样。每处只保留位置、比例和偏转角。"""
import bpy,json,numpy as np
from math import sin,cos,tau
from collections import defaultdict
import mesh as core
from icon_forms import shell,V
forms=json.loads((core.ROOT/'art/cinema/lightcups.json').read_text())
def color_flame(m):
    # 保留原来按高度、时刻控制的发光强度，只给迎光面和火尖上色。
    nodes=m.node_tree.nodes;links=m.node_tree.links
    b=nodes.get('Principled BSDF')
    def node(ty,x,y):
        q=nodes.new('ShaderNode'+ty);q.location=(x,y);return q
    geo=node('NewGeometry',-988,630)
    d=node('VectorMath',-791,637);d.operation='DOT_PRODUCT'
    links.new(geo.outputs['Incoming'],d.inputs[0]);links.new(geo.outputs['Normal'],d.inputs[1])
    grad=node('ValToRGB',-516,613)
    links.new(d.outputs['Value'],grad.inputs[0])
    rr=grad.color_ramp
    rr.interpolation='EASE'
    tint=b.inputs['Emission Color'].default_value[:3]
    rr.elements[0].color=tuple(c*x for c,x in zip(tint,(.67,.308,.166)))+(1,)
    rr.elements[1].color=tuple(c*x+j for c,x,j in zip(tint,(1.605,1.89,1.634),(.209,.139,.058)))+(1,)
    rr.elements.new(.465).color=tuple(c*x for c,x in zip(tint,(1.016,.912,.73)))+(1,)
    links.new(grad.outputs[0],b.inputs['Emission Color'])
    b.inputs['Roughness'].default_value=.319
    b.inputs['Base Color'].default_value=tuple(x*.082 for x in tint)+(1,)
    m.diffuse_color=tuple(tint)+(1,)
def wick_material(source,tag):
    """檐前近火的灯芯、内焰和外焰沿车旋截面渐变。保留源材质的分层点灯属性。"""
    m=source.copy()
    m.name=tag
    tree=m.node_tree
    def node(name,x,y):
        n=tree.nodes.new('ShaderNode'+name);n.location=(x,y);return n
    bs=tree.nodes.get('Principled BSDF')
    link=tree.links.new
    geo=node('TexCoord',-1144,1090)
    uv=node('SeparateXYZ',-929,1090)
    link(geo.outputs['UV'],uv.inputs[0])
    fade=node('ValToRGB',-714,1090)
    link(uv.outputs[1],fade.inputs[0])
    stops=[(0,(.071,.103,.289)),(.106,(.224,.146,.283)),(.189,(.918,.494,.259)),
        (.328,(1.245,1.16,.931)),(.51,(1.025,1.034,.892)),(.732,(.881,.713,.436)),
        (1,(.549,.372,.256))]
    ramp=fade.color_ramp;ramp.interpolation='B_SPLINE'
    for i,(t,v) in enumerate(stops):
        k=ramp.elements[i] if i<2 else ramp.elements.new(t)
        k.position=t;k.color=(*v,1)
    mult=node('MixRGB',-341,920)
    mult.blend_type='MULTIPLY';mult.inputs[0].default_value=1
    link(bs.inputs['Emission Color'].links[0].from_socket,mult.inputs[1])
    link(fade.outputs[0],mult.inputs[2]);link(mult.outputs[0],bs.inputs['Emission Color'])
    bs.inputs['Emission Strength'].default_value*=.83
    return m
def surface(section,material,n=14,bulge=0,turn=0):
    rings=[]
    for z,r in section:
        points=[]
        for i in range(n):
            a=i*tau/n
            rad=r*(1+bulge*cos(6*a))
            points.append(V((rad*cos(a)+turn*max(0,z)**1.682,rad*sin(a),z)))
        rings.append(points)
    shell(rings,material)
def prototype(form,fire):
    if form=='stay':
        core.rod((0,0,-.01),(0,0,1.06),1.,'brassShadow',7,.71)
    elif form=='wick':
        surface(forms['tongue'],fire,40,0,.113)
    elif form=='cup':
        surface(forms['foot'],'brassShadow',24,.052)
        surface(forms['lip'],'chased',18)
        surface(forms['pool'],'charcoal')
        surface(forms['stem'],'brassShadow',10)
        surface(forms['flame'],fire,15,0,.124)
    elif form=='glass':
        surface(forms['jewel'],fire,18,.041)
        surface(forms['collar'],'oldgold',12)
        surface([[-z,r] for z,r in reversed(forms['collar'])],'oldgold',12)
    else:
        surface(forms['jewel'],fire,12)
def group_lights(tag,sample,pins):
    indexes=defaultdict(list)
    for form,i,center,r,c in sample:
        indexes[(form,c)].append((center,r,i))
        if form=='cup':
            x,z,y=pins[i]
            mounting=V((x,-y,z))*.001
            bottom=V((0,0,-1.07*r*(1+.079*sin(i*.54))))
            beam=mounting-bottom
            assert beam.length>0.001,(i,beam)
            angle=beam.to_track_quat('Z','Y').to_euler('XYZ')
            size=max(.0053,.154*r)
            indexes[('stay',0)].append((center+bottom,(size,size,beam.length),angle[:]))
    for (form,c),items in indexes.items():
        name=tag+' · '+{'cup':'灯盏','glass':'琉璃珠','star':'小灯','stay':'盏托','wick':'檐火'}[form]+' · '+str(c+1)
        stem='灯样 · '+name
        fire='Fire'+str(c)
        if form=='wick':
            label='檐火 · '+name
            core.mats[label]=wick_material(core.mats[fire],label);fire=label
        with core.batch(stem):prototype(form,fire)
        ref=core.objects[stem]
        ref.hide_render=True;ref.hide_set(True)
        ref['说明']='修改这件灯样可同时更新同组灯火。'
        install=bpy.data.meshes.new(name)
        install.from_pydata([p[:] for p,_,_ in items],[],[])
        for attr,values in [
            ('size',[r if form=='stay' else (r,r,r*(1+.079*sin(j*.54))) for _,r,j in items]),
            ('angle',[j if form=='stay' else (0,0,.73*sin(j*1.241)+.14*cos(j*2.971)) for _,_,j in items])]:
            slot=install.attributes.new(attr,'FLOAT_VECTOR','POINT')
            slot.data.foreach_set('vector',np.asarray(values,np.float32).ravel())
        install.update()
        ob=bpy.data.objects.new('列灯 · '+name,install);core.col.objects.link(ob)
        ob['数量']=len(items);ob['灯型']=form;ob['色号']=c
        tree=bpy.data.node_groups.new('安灯 · '+name,'GeometryNodeTree')
        ob.modifiers.new('逐位安灯','NODES').node_group=tree
        for name,io in [('Geometry','INPUT'),('Geometry','OUTPUT')]:
            tree.interface.new_socket(name=name,in_out=io,socket_type='NodeSocketGeometry')
        link=tree.links.new
        def node(k,x,y):
            q=tree.nodes.new(k);q.location=(x,y);return q
        entry=node('NodeGroupInput',-657,337)
        fit=node('GeometryNodeInstanceOnPoints',-65,137)
        link(entry.outputs[0],fit.inputs['Points'])
        info=node('GeometryNodeObjectInfo',-653,94)
        info.inputs['Object'].default_value=ref
        link(info.outputs['Geometry'],fit.inputs['Instance'])
        for i,(field,attr) in enumerate([('Scale','size'),('Rotation','angle')]):
            axis=node('GeometryNodeInputNamedAttribute',-379,-381+234*i)
            axis.data_type='FLOAT_VECTOR';axis.inputs['Name'].default_value=attr
            link(axis.outputs['Attribute'],fit.inputs[field])
        output=node('NodeGroupOutput',208,197)
        link(fit.outputs['Instances'],output.inputs[0])
        print('LIGHTS',ob.name,len(items),flush=True)
