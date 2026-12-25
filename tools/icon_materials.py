"""夜色中的矿彩、贴金和锦衣。Web 版读取同一调色表，独立计算织金反射。"""
surfaces={
    'kingScale':('ffffff',.144,.405,.274,'dragon'),
    'lotusFlame':('ffffff',.119,.45,.566,'dragon'),
    'dragonIris':('ffffff',.067,.227,.89,'dragon'),
    'dragonJade':('107b76',.206,.411,.117),
    'dragonSea':('145e70',.222,.383,.135),
    'dragonFoil':('eb9847',.425,.32,.251,'patina'),
    'dragonIvory':('ffddb0',.207,.302,.142),
    'dragonLacquer':('af2423',.168,.291,.131),
    'dragonNight':('311420',.056,.483,.013),
    'dragonOchre':('9e4225',.321,.389,.077,'patina'),
    'dragonPupil':('120e15',.133,.114,.039),
    'dragonEyeWhite':('ffe7a9',.043,.297,1.015),
    'dragonAntler':('dc9342',.296,.397,.193),
    'litHorn':('ffbf63',.383,.335,.458),
    'straw':('bd8042',.033,.717,.033,'roughwood'),
    'wickGold':('ffd177',.023,.389,3.61),
    'enamelFace':('ffffff',.016,.58,.024,'gesso'),
    'whiteClay':('f4cfaa',.013,.556,.025),
    'nail':('f4b291',.031,.315,.012),'warmClay':('df9b72',.012,.586,.018),
    'cinnabar':('ac2630',.017,.433,.046),'rouge':('d34644',.026,.426,.033),
    'underglaze':('652e2c',0,.53,.002),'burntSienna':('974d37',.018,.583,.008),
    'pupil':('24171b',.019,.429,.002),'sclera':('e2bea1',.04,.317,.026),
    'sable':('231821',.056,.45,.006),'indianInk':('13111b',.132,.327,.018),
    'hairLine':('3c2932',.102,.421,.006),
    'brassShadow':('935023',.672,.403,.036,'patina'),
    'chased':('f4b958',.667,.298,.132,'patina'),
    'ricePearl':('fff5d9',.247,.202,.21),
    'kingfisher':('23b4aa',.249,.18,.14),'coral':('cf3529',.172,.204,.102),
    'lapis':('16497a',.276,.226,.099),'celadon':('98d5ad',.142,.294,.14),
    'kasaya':('ffffff',.073,.555,.066,'kasaya'),
    'floss':('fff6d7',.149,.463,.118,'kasaya'),
    'kiteInk':('141527',.027,.536,.132),
    'kiteRed':('e1392b',.013,.63,.416,'satin'),
    'kiteSkin':('ffe3b5',.018,.562,.449),
    'kiteMetal':('ffd479',.215,.41,.57,'patina'),
    'kiteFan':('ffffff',.027,.572,.64,'blossom'),
    'kitePaint':('ffffff',.027,.581,.506,'kasaya'),
    'kiteTrim':('fef3ce',.03,.572,.508,'satin'),
    'verdigris':('285553',.233,.478,.029,'patina'),
    'malachite':('45a899',.23,.374,.044,'patina'),
    'glaze':('12676b',.244,.274,.05,'patina'),
    'tooth':('f8dba8',.126,.277,.047),
    'elephantClay':('eadbc1',.062,.458,.052),
    'elephantEar':('e1b490',.051,.591,.045)
}
def bind_pigment(n,k,nodes,link,image,tex,bs):
    if n=='gesso':
        bs.inputs['IOR'].default_value=1.397
        bs.inputs['Coat Weight'].default_value=.07
        bs.inputs['Coat Roughness'].default_value=.348
    if n=='kasaya':
        # 赤、绿两通道的共亮度给出金线。丝面绒光与刺绣高光分开处理。
        sep=nodes.new('ShaderNodeSeparateColor');sep.location=(-644,584)
        link(tex.outputs[0],sep.inputs[0])
        m=nodes.new('ShaderNodeMath');m.operation='MINIMUM';m.location=(-467,639)
        link(sep.outputs[0],m.inputs[0]);link(sep.outputs[1],m.inputs[1])
        ramp=nodes.new('ShaderNodeMapRange');ramp.location=(-268,680);ramp.interpolation_type='SMOOTHERSTEP'
        for j,val in enumerate((.117,.457,.029,.393 if k!='kitePaint' else .126)):
            ramp.inputs[1+j].default_value=val
        link(m.outputs[0],ramp.inputs[0]);link(ramp.outputs[0],bs.inputs['Metallic'])
        bs.inputs['Sheen Weight'].default_value=.132
        bs.inputs['Sheen Roughness'].default_value=.365
    if n=='dragon':
        bs.inputs['Coat Weight'].default_value=.528 if k=='dragonIris' else .173
        bs.inputs['Coat Roughness'].default_value=.123 if k=='dragonIris' else .263
        if k!='dragonIris':
            sep=nodes.new('ShaderNodeSeparateColor');sep.location=(-654,669);link(tex.outputs[0],sep.inputs[0])
            foil=nodes.new('ShaderNodeMapRange');foil.location=(-444,693)
            foil.interpolation_type='SMOOTHERSTEP'
            for j,val in enumerate((.186,.843,.047,.498)):
                foil.inputs[1+j].default_value=val
            link(sep.outputs[0],foil.inputs[0]);link(foil.outputs[0],bs.inputs['Metallic'])
    texNormal=image(n+'-normal' if n in ('kasaya','dragon') else 'satin-normal',-1130,-212,False)
    normal=nodes.new('ShaderNodeNormalMap');normal.location=(-785,-254)
    normal.inputs['Strength'].default_value=.063 if n=='gesso' else .165 if k=='dragonIris' else .619
    link(texNormal.outputs[0],normal.inputs['Color'])
    if n=='kasaya':
        bump=nodes.new('ShaderNodeBump');bump.location=(-440,-120)
        bump.inputs['Strength'].default_value=.257
        bump.inputs['Distance'].default_value=.00126
        link(normal.outputs['Normal'],bump.inputs['Normal'])
        link(tex.outputs[0],bump.inputs['Height'])
        link(bump.outputs[0],bs.inputs['Normal'])
    else:link(normal.outputs['Normal'],bs.inputs['Normal'])
def glaze(k,bs):
    if k in ('kingfisher','lapis','coral','ricePearl','celadon','tooth','dragonPupil','dragonEyeWhite','dragonIvory'):
        bs.inputs['Coat Weight'].default_value=.45
        bs.inputs['Coat Roughness'].default_value=.12
        bs.inputs['IOR'].default_value=1.56
    if k in ('elephantClay','elephantEar','whiteClay','tooth','nail','kiteSkin','malachite','glaze','verdigris','kiteInk','dragonSea','dragonJade','dragonLacquer','litHorn','dragonAntler'):
        # 用模型自身的坐标生成矿物涂层的细微起伏，反光随肌理转折。
        tree=bs.id_data;nodes=tree.nodes
        def node(tag,x,y):
            obj=nodes.new('ShaderNode'+tag);obj.location=(x,y);return obj
        geo=node('TexCoord',-980,0)
        pigment=node('TexNoise',-715,0)
        pigment.inputs['Scale'].default_value=526 if k.startswith('kite') else (126 if k.startswith('elephant') else 317)
        pigment.inputs['Detail'].default_value=4.6
        pigment.inputs['Roughness'].default_value=.638
        tree.links.new(geo.outputs['Object'],pigment.inputs['Vector'])
        bump=node('Bump',-401,-214)
        bump.inputs['Strength'].default_value=.168 if k not in ('kiteSkin','whiteClay','nail') else .067
        bump.inputs['Distance'].default_value=.00148
        tree.links.new(pigment.outputs[0],bump.inputs['Height']);tree.links.new(bump.outputs[0],bs.inputs['Normal'])
        value=node('MapRange',-414,175);value.inputs[3].default_value=surfaces[k][2]-.129;value.inputs[4].default_value=surfaces[k][2]+.112
        tree.links.new(pigment.outputs[0],value.inputs[0]);tree.links.new(value.outputs[0],bs.inputs['Roughness'])
        bs.inputs['Coat Weight'].default_value=.133 if k not in ('kiteSkin','kiteInk') else .034
        bs.inputs['Coat Roughness'].default_value=.246
    if k in ('indianInk','hairLine'):
        if 'Anisotropic IOR Level' in bs.inputs:bs.inputs['Anisotropic IOR Level'].default_value=.413


# 三向投影的矿彩层。与实时版读取同一张无缝纹版，凹凸、颜料和点金各占一个通道。
finish={'dragonJade':1,'dragonSea':1,'dragonLacquer':.92,'dragonAntler':.86,
        'litHorn':.65,'dragonIvory':.46,'dragonOchre':.77,'dragonFoil':.67}
def ground(k,bs,nodes,link,image):
    intensity=finish[k]
    def node(tag,x,y):
        item=nodes.new('ShaderNode'+tag);item.location=(x,y);return item
    def math_node(op,x,y,a,b):
        n=node('Math',x,y);n.operation=op
        for index,val in enumerate((a,b)):
            if isinstance(val,(float,int)):n.inputs[index].default_value=val
            else:link(val,n.inputs[index])
        return n.outputs[0]
    geo=node('TexCoord',-1618,-815)
    scale=node('VectorMath',-1431,-814)
    scale.operation='SCALE';scale.inputs['Scale'].default_value=.744
    link(geo.outputs['Object'],scale.inputs[0])
    mask=image('dragon-ground',-1237,-796,False)
    mask.label='漆底、矿彩、撒金';mask.projection='BOX';mask.projection_blend=.46
    link(scale.outputs[0],mask.inputs[0])
    split=node('SeparateColor',-915,-797)
    link(mask.outputs[0],split.inputs[0])
    layer=node('MapRange',-695,-631)
    layer.interpolation_type='SMOOTHERSTEP'
    for i,x in enumerate([.152,.68,0,.476*intensity]):layer.inputs[1+i].default_value=x
    link(split.outputs[2],layer.inputs[0])
    shade=math_node('SUBTRACT',-711,-930,split.outputs[1],.512)
    pigmentation=math_node('MULTIPLY',-510,-910,shade,.797*intensity)
    chroma=math_node('ADD',-302,-900,pigmentation,1.)
    base=node('MixRGB',-109,-900)
    base.blend_type='MULTIPLY';base.inputs[0].default_value=1.
    if bs.inputs[0].is_linked:link(bs.inputs[0].links[0].from_socket,base.inputs[1])
    else:base.inputs[1].default_value=bs.inputs[0].default_value
    link(chroma,base.inputs[2])
    flecks=node('MixRGB',91,-656)
    link(base.outputs[0],flecks.inputs[1])
    link(layer.outputs[0],flecks.inputs[0])
    flecks.inputs[2].default_value=(.911,.566,.219,1)
    link(flecks.outputs[0],bs.inputs['Base Color'])
    factor=math_node('MULTIPLY',-480,-1153,layer.outputs[0],(0.695-surfaces[k][1])/.476)
    link(math_node('ADD',-282,-1169,factor,surfaces[k][1]),bs.inputs['Metallic'])
    rough=math_node('ADD',-25,-1174,math_node('MULTIPLY',-262,-1360,shade,.253*intensity),surfaces[k][2]-.028)
    link(math_node('SUBTRACT',162,-1163,rough,math_node('MULTIPLY',-51,-1384,layer.outputs[0],.363)),bs.inputs['Roughness'])
    bump=node('Bump',151,-1526)
    bump.inputs['Strength'].default_value=.74*intensity
    bump.inputs['Distance'].default_value=.00071
    link(split.outputs[0],bump.inputs['Height'])
    if bs.inputs['Normal'].is_linked:link(bs.inputs['Normal'].links[0].from_socket,bump.inputs['Normal'])
    link(bump.outputs[0],bs.inputs['Normal'])
    bs.inputs['Coat Weight'].default_value=.211 if k!='dragonIvory' else .401
    bs.location=(480,20)
    nodes.get('Material Output').location=(826,20)
