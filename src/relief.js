// 薄纸、丝带和冠叶两面均可见。每个顶点保存正反两面的短程光线遮蔽量。
const shaded=new WeakMap()
export function withRelief(base){
  if(shaded.has(base))return shaded.get(base)
  const mat=base.clone()
  mat.name=base.name
  mat.customProgramCacheKey=()=>base.customProgramCacheKey()+'|relief'
  mat.onBeforeCompile=(shader,renderer)=>{
    base.onBeforeCompile(shader,renderer)
    shader.vertexShader='attribute vec2 _relief; varying vec2 vRelief;\n'+shader.vertexShader.replace('#include <begin_vertex>',`
      #include <begin_vertex>
      vRelief=_relief;
    `)
    shader.fragmentShader='varying vec2 vRelief;\n'+shader.fragmentShader.replace('#include <aomap_fragment>',`
      #include <aomap_fragment>
      float cavity=clamp(gl_FrontFacing?vRelief.x:vRelief.y,0.,1.);
      float vis=1.-cavity;
      float localAO=mix(.118,1.,vis*(.74+.26*vis));
      // 环境反射受衣褶与珠饰遮蔽。保留高光锐度和火光的原有动态变化。
      reflectedLight.indirectDiffuse*=mix(vec3(1.,.946,.908),vec3(1.),vis)*localAO;
      reflectedLight.directDiffuse*=mix(.50,1.,localAO);
      reflectedLight.indirectSpecular*=mix(.096,1.,localAO);
      reflectedLight.directSpecular*=mix(.40,1.,localAO);
      totalEmissiveRadiance*=mix(.32,1.,vis);
    `)
  }
  shaded.set(base,mat)
  return mat
}
