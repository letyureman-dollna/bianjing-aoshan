"""山后灯光与水面。以一个入水点为中心做衰减的环形法线，所有参数烘在材质节点中。"""
import bpy, math
from mathutils import Vector
def area(s,name,origin,target,color,watts,width,height=None):
    ld=bpy.data.lights.new(name,'AREA')
    ld.color=color;ld.energy=watts;ld.shape='RECTANGLE' if height else 'DISK';ld.size=width
    if height:ld.size_y=height
    obj=bpy.data.objects.new(name,ld)
    s.collection.objects.link(obj)
    obj.location=origin
    obj.rotation_euler=(Vector(target)-Vector(origin)).to_track_quat('-Z','Y').to_euler()
    return obj
def wet(label,kind):
    reservoir=kind=='pool'
    still=kind in ('pool','pail')
    along=kind=='slot'
    mat=bpy.data.materials.new(label);mat.use_nodes=True
    mat.cycles.emission_sampling='NONE'
    nt=mat.node_tree
    def node(typ,x,y):
        n=nt.nodes.new('ShaderNode'+typ)
        n.location=(x,y)
        return n
    def animate(socket,values):
        for f,v in values:
            socket.default_value=v
            socket.keyframe_insert('default_value',frame=f)
    attach=nt.links.new
    def link(src,dest):
        if hasattr(src,'node'):attach(src,dest)
        else:dest.default_value=src
    def op(k,a,b,x,y):
        m=node('Math',x,y)
        m.operation=k
        link(a,m.inputs[0])
        if b is not None:link(b,m.inputs[1])
        return m.outputs[0]
    def vec(k,a,b,x,y,out=0):
        m=node('VectorMath',x,y)
        m.operation=k
        link(a,m.inputs[0])
        link(b,m.inputs[1])
        return m.outputs[out]
    p=nt.nodes.get('Principled BSDF')
    p.location=(1200,340);nt.nodes.get('Material Output').location=(1540,340)
    p.inputs['Base Color'].default_value=(.029,.093,.116,1.) if reservoir else (.649,.829,.932,1.)
    p.inputs['Transmission Weight'].default_value=.145 if reservoir else .926
    p.inputs['Roughness'].default_value=.085 if still else .056
    p.inputs['Coat Weight'].default_value=.62 if reservoir else .468
    p.inputs['Coat Roughness'].default_value=.044 if still else .034
    p.inputs['Coat IOR'].default_value=1.333
    p.inputs['IOR'].default_value=1.333
    p.inputs['Metallic'].default_value=.134 if reservoir else 0
    pos=node('NewGeometry',-2030,70).outputs['Position']
    scale=(1.,1.,1.) if still else (1.71,.673,1.04) if along else (1.438,1.32,.488)
    xyz=vec('MULTIPLY',pos,scale,-1800,70)
    n=node('TexNoise',-1490,70)
    n.noise_dimensions='4D'
    n.inputs['Scale'].default_value=6.04 if reservoir else 11.73
    n.inputs['Detail'].default_value=3.51
    n.inputs['Roughness'].default_value=.587
    attach(xyz,n.inputs['Vector'])
    animate(n.inputs['W'],[(1,0.),(385,18. if still else 98.)])
    bump=node('Bump',850,46)
    bump.inputs['Strength'].default_value=.377 if reservoir else .547 if still else .61
    bump.inputs['Distance'].default_value=.023 if reservoir else .012 if still else .027
    height=n.outputs['Fac']
    if reservoir:
        # 投影到模型水柜的水平面。水抵达在第 81 帧附近，主波在入水后向四周散开。
        flat=vec('MULTIPLY',pos,(1.,1.,0.),-1780,740)
        d=vec('DISTANCE',flat,(0,11.464,0.),-1530,750,1)
        pert=op('MULTIPLY',n.outputs[0],.114,-1190,362)
        r=op('ADD',d,pert,-936,640)
        phase=node('Value',-1150,1060)
        animate(phase.outputs[0],[(78,0.),(80,0.),(89,.469),(102,1.185),(122,2.32),(130,2.49)])
        slide=op('SUBTRACT',r,phase.outputs[0],-720,740)
        wave=op('SINE',op('MULTIPLY',slide,36.33,-495,870),None,-290,870)
        gate=op('MULTIPLY',op('SUBTRACT',.118,slide,-488,635),9.56,-279,635)
        gate.node.use_clamp=True
        falloff=op('DIVIDE',.357,op('ADD',r,.226,-644,376),-423,366)
        falloff.node.use_clamp=True
        strength=node('Value',-489,1110)
        animate(strength.outputs[0],[(1,0.),(80,0.),(84,.79),(87,1.),(95,.765),(114,.21),(133,0.),(385,0.)])
        h=op('MULTIPLY',wave,gate,-74,852)
        h=op('MULTIPLY',h,falloff,147,806)
        h=op('MULTIPLY',strength.outputs[0],h,344,710)
        height=op('ADD',h,n.outputs[0],582,428)
        center=vec('SUBTRACT',flat,(0.,11.46,0.),-1270,1660)
        axes=vec('MULTIPLY',center,(.574,1.,1.),-1070,1660)
        ring=vec('DISTANCE',axes,(0.,0.,0.),-872,1660,1)
        foam=node('TexNoise',-816,2204)
        foam.noise_dimensions='4D'
        foam.inputs['Scale'].default_value=46.6;foam.inputs['Detail'].default_value=2.15
        animate(foam.inputs['W'],[(1,0.),(385,101.)])
        attach(pos,foam.inputs['Vector'])
        radius=op('ADD',ring,op('MULTIPLY',n.outputs[0],.291,-636,1387),-458,1652)
        inside=op('MULTIPLY',op('SUBTRACT',.409,radius,-255,1595),8.9,-27,1618)
        inside.node.use_clamp=True
        flecks=op('MULTIPLY',op('SUBTRACT',foam.outputs['Fac'],.401,-437,2018),4.06,-208,2018)
        flecks.node.use_clamp=True
        speckle=op('MULTIPLY',inside,op('POWER',flecks,2.4,85,2018),280,1692)
        force=node('Value',49,1420)
        animate(force.outputs[0],[(1,0.),(80,0.),(84,1.51),(91,1.4),(96,.58),(100,.14),(110,0.),(385,0.)])
        bright=op('MULTIPLY',speckle,force.outputs[0],535,1462)
        p.inputs['Emission Color'].default_value=(.77,1.41,2.04,1.)
        attach(bright,p.inputs['Emission Strength'])
    attach(height,bump.inputs['Height'])
    attach(bump.outputs[0],p.inputs['Normal'])
    attach(bump.outputs[0],p.inputs['Coat Normal'])
    # 暗处保留水膜对天空的冷色反射。高光由入射角与四周实际灯位决定。
    if not reservoir:
        ramp=node('ValToRGB',-610,-260)
        ramp.color_ramp.interpolation='EASE'
        ramp.color_ramp.elements[0].position=.345
        ramp.color_ramp.elements[0].color=(.004,.034,.058,1.)
        ramp.color_ramp.elements[1].position=.753
        ramp.color_ramp.elements[1].color=(1.38,2.29,3.18,1.)
        e=ramp.color_ramp.elements.new(.585)
        e.color=(.042,.166,.248,1.)
        attach(n.outputs[0],ramp.inputs['Fac'])
        attach(ramp.outputs[0],p.inputs['Emission Color'])
        p.inputs['Emission Strength'].default_value=.29 if kind=='pail' else .256
    return mat
def setup(s):
    area(s,'槽前灯芯余光',(.218,13.117,24.132),(0,15.42,23.827),(1,.539,.249),49,.79,.419)
    area(s,'柜边灯笼反光',(1.482,10.426,23.295),(-.17,11.955,22.37),(1,.503,.203),36,.321,.887)
    area(s,'山后冷月',(-2.56,16.26,27.44),(.29,15.5,23.13),(.29,.485,1),323,1.71)
    area(s,'入水冷光',(-.964,12.072,23.25),(0,11.56,21.99),(.273,.666,1),13,.064,1.003)
    area(s,'水边窄光',(-1.259,14.301,23.081),(.31,14.85,23.26),(.184,.539,1),52,.213,1.408)
    area(s,'溢水的灯缘',(-.539,15.91,24.62),(.13,14.976,23.32),(.606,.754,1.),46,.99,.067)
    area(s,'冷光映底',(.029,13.23,23.863),(0,11.39,22.026),(.733,.873,1.),57,1.97,.105)
    for key,tag,names in [
      ('sheet','水帘 · 灯下反射',['入柜水花','桶沿溢流','水漫桶沿']),
      ('slot','槽中薄水',['槽中行水']),
      ('pail','悬桶水面',['桶中水面']),
      ('pool','木柜 · 余波',['CisternWater'])]:
        m=wet(tag,key)
        for name in names:
            obj=s.objects[name]
            assert len(obj.data.materials)==1
            obj.data.materials[0]=m

