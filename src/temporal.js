import * as T from 'three'
import {Pass,FullScreenQuad} from 'three/addons/postprocessing/Pass.js'
import {CopyShader} from 'three/addons/shaders/CopyShader.js'

// 半浮点时域抗锯齿。前帧颜色和视深放在同一张 RGBA 图，取样位置由相机矩阵重投影。
// 新显露区域、越界和运动物体的颜色差异会降低前帧权重。
const vertexShader=`
  varying vec2 vUv;
  void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}
`
const fragmentShader=`
  varying vec2 vUv;
  uniform sampler2D tex,history,depth;
  uniform mat4 reprojection;
  uniform vec2 invSize;
  uniform float mixHistory,fixedShot;
  uniform vec2 nf;
  float zView(float depth){
    return nf.x*nf.y/(nf.y-depth*(nf.y-nf.x));
  }
  float luma(vec3 c){return dot(c,vec3(.24,.68,.08));}
  vec3 tone(vec3 c){return c/(1.+.36*luma(c));}
  vec3 linearLight(vec3 c){return c/max(.004,1.-.36*luma(c));}
  void main(){
    vec3 src=max(vec3(0.),texture2D(tex,vUv).rgb);
    if(fixedShot>.5){
      if(mixHistory>.0)src=mix(src,texture2D(history,vUv).rgb,mixHistory);
      gl_FragColor=vec4(src,1.);
      return;
    }
    float z=texture2D(depth,vUv).r;
    vec4 old=reprojection*vec4(vUv*2.-1.,z*2.-1.,1.);
    float distance=zView(z);
    gl_FragColor=vec4(src,distance);
    if(mixHistory<.001||old.w<=0.)return;
    vec3 uvz=old.xyz/old.w*.5+.5;
    if(any(lessThan(uvz,vec3(.0)))||any(greaterThan(uvz,vec3(1.00001))))return;
    vec4 prev=texture2D(history,uvz.xy);
    float expected=zView(uvz.z);
    float motion=length((uvz.xy-vUv)/invSize);
    float edgeQuality=1.-smoothstep(.005,.074,abs(expected-prev.a)/max(.1,expected));
    vec3 a=tone(src);
    vec3 b=tone(texture2D(tex,vUv+vec2(invSize.x,0.)).rgb);
    vec3 c=tone(texture2D(tex,vUv-vec2(invSize.x,0.)).rgb);
    vec3 d=tone(texture2D(tex,vUv+vec2(0.,invSize.y)).rgb);
    vec3 e=tone(texture2D(tex,vUv-vec2(0.,invSize.y)).rgb);
    vec3 lo=min(min(a,b),min(min(c,d),e)),hi=max(max(a,b),max(max(c,d),e));
    vec3 center=.5*(hi+lo);
    vec3 extent=(hi-lo)*.521+.006;
    vec3 sampleColor=tone(prev.rgb);
    vec3 delta=(sampleColor-center)/extent;
    float scale=max(max(abs(delta.x),abs(delta.y)),abs(delta.z));
    vec3 checked=center+(sampleColor-center)/max(1.,scale);
    float speed=smoothstep(1.3,28.,motion);
    float change=smoothstep(.095,.67,abs(luma(a)-luma(checked)));
    float keep=mixHistory*(1.-speed*.46)*(1.-change*.36)*mix(.53,1.,edgeQuality);
    vec3 outColor=linearLight(mix(a,checked,keep));
    gl_FragColor=vec4(outColor,distance);
  }
`
function halton(i,base){
  let k=1,q=0
  while(i>0){k/=base;q+=k*(i%base);i=Math.floor(i/base)}
  return q
}
// 静帧分 4 × 4 个区取样。横纵各用 16 个不同的子像素位置，中心均值不变。
export function filmSample(i){
  const x=i%4,y=Math.floor(i/4)
  return [(4*x+(y+2*x)%4+.5)/16-.5,(4*y+(x+2*y+1)%4+.5)/16-.5]
}
export class TemporalPass extends Pass{
  constructor(camera,air){
    super()
    const target=()=>new T.WebGLRenderTarget(1,1,{type:T.HalfFloatType,depthBuffer:false})
    this.back=target();this.front=target()
    this.fixedShot=false
    this.camera=camera
    this.air=air
    this.previous=new T.Matrix4()
    this.matrix=new T.Matrix4()
    this.sourceProjection=new T.Matrix4()
    this.sourceInverse=new T.Matrix4()
    const u=this.u={
      tex:{value:null},depth:{value:null},history:{value:null},
      nf:{value:new T.Vector2(camera.near,camera.far)},
      invSize:{value:new T.Vector2(1,1)},mixHistory:{value:0},fixedShot:{value:0},
      reprojection:{value:new T.Matrix4()}
    }
    this.blend=new FullScreenQuad(new T.ShaderMaterial({vertexShader,fragmentShader,uniforms:u,depthTest:false,depthWrite:false}))
    this.copy=new FullScreenQuad(new T.ShaderMaterial({...CopyShader,uniforms:T.UniformsUtils.clone(CopyShader.uniforms),depthTest:false,depthWrite:false}))
    this.reset()
  }
  reset(){this.samples=0}
  setSize(w,h){
    this.back.setSize(w,h)
    this.front.setSize(w,h)
    this.u.invSize.value.set(1/w,1/h)
    this.reset()
  }
  begin(){
    if(!this.enabled)return
    const c=this.camera
    this.sourceProjection.copy(c.projectionMatrix)
    this.sourceInverse.copy(c.projectionMatrixInverse)
    const n=1+this.samples%16
    const px=this.u.invSize.value
    const [dx,dy]=this.fixedShot?filmSample(n-1):[(halton(n,2)-.5)*.905,(halton(n,3)-.5)*.905]
    c.projectionMatrix.elements[8]+=dx*2*px.x
    c.projectionMatrix.elements[9]+=dy*2*px.y
    c.projectionMatrixInverse.copy(c.projectionMatrix).invert()
  }
  end(){
    if(!this.enabled)return
    this.camera.projectionMatrix.copy(this.sourceProjection)
    this.camera.projectionMatrixInverse.copy(this.sourceInverse)
  }
  render(renderer,write,read){
    const c=this.camera,u=this.u
    u.tex.value=read.texture
    u.depth.value=this.air.uniforms.tDepth.value
    u.history.value=this.back.texture
    u.fixedShot.value=Number(this.fixedShot)
    const weight=this.samples/(this.samples+1)
    u.mixHistory.value=this.fixedShot?weight:Math.min(.822,weight)
    this.matrix.multiplyMatrices(c.projectionMatrix,c.matrixWorldInverse)
    u.reprojection.value.multiplyMatrices(this.previous,c.matrixWorld).multiply(c.projectionMatrixInverse)
    renderer.setRenderTarget(this.front)
    this.blend.render(renderer)
    this.previous.copy(this.matrix)
    this.copy.material.uniforms.tDiffuse.value=this.front.texture
    renderer.setRenderTarget(write)
    this.copy.render(renderer)
    const old=this.back;this.back=this.front;this.front=old
    this.samples++
  }
  dispose(){
    this.back.dispose();this.front.dispose()
    this.blend.material.dispose();this.copy.material.dispose()
    this.blend.dispose();this.copy.dispose()
  }
}

