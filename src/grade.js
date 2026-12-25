import * as T from 'three'
import {TemporalPass} from './temporal.js'
import {aerial} from './optics.js'
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js'
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js'
import {ShaderPass} from 'three/addons/postprocessing/ShaderPass.js'
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js'
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js'
import {FXAAShader} from 'three/addons/shaders/FXAAShader.js'

export function lens(renderer,scene,camera,u){
  const target=new T.WebGLRenderTarget(1,1,{type:T.HalfFloatType,depthBuffer:true,samples:0})
  const composer=new EffectComposer(renderer,target)
  for(const rt of [composer.renderTarget1,composer.renderTarget2]){
    rt.depthTexture=new T.DepthTexture(rt.width,rt.height,T.UnsignedIntType)
  }
  const render=new RenderPass(scene,camera)
  const air=aerial(camera,u)
  const temporal=new TemporalPass(camera,air)
  const bloom=new UnrealBloomPass(new T.Vector2(1,1),.287,.54,.945)
  const grade=new ShaderPass({
    uniforms:{tDiffuse:{value:null},amount:{value:.127},resolution:u.resolution,sharpness:{value:.153},moonlight:{value:0}},
    vertexShader:`varying vec2 screenPos;
    void main(){ screenPos=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader:`
      varying vec2 screenPos;
      uniform sampler2D tDiffuse;
      uniform float amount,sharpness,moonlight;
      uniform vec2 resolution;
      void main(){
        vec2 p=screenPos-.5;
        vec3 c=texture2D(tDiffuse,screenPos).rgb;
        if(sharpness>.001){
          vec2 i=1./resolution;
          vec3 n=texture2D(tDiffuse,screenPos+vec2(0,i.y)).rgb;
          vec3 s=texture2D(tDiffuse,screenPos-vec2(0,i.y)).rgb;
          vec3 w=texture2D(tDiffuse,screenPos+vec2(i.x,0)).rgb;
          vec3 e=texture2D(tDiffuse,screenPos-vec2(i.x,0)).rgb;
          vec3 d=4.*c-n-s-w-e;
          vec3 guard=(.033+c)*.293;
          c+=clamp(d*sharpness,-guard,guard);
        }
        float br=dot(c,vec3(.26,.68,.06));
        // 收灯后减去暖色溢光，阴影转冷，月面高光保留。
        vec3 cold=mix(c,vec3(br),.216)*vec3(.318,.589,.773)+vec3(.0017,.0028,.0048);
        c=mix(c,cold,moonlight*(1.-.76*smoothstep(.46,1.55,br)));
        vec3 roll=mix(vec3(.94,.98,1.081),vec3(1.079,1.001,.957),smoothstep(.078,1.,br));
        c*=roll;
        c=max(vec3(0.),mix(vec3(br),c,1.047)-.0028);
        float v=1.-smoothstep(.11,.517,dot(p,p))*amount*2.49;
        gl_FragColor=vec4(c*v,1.);
      }`})
  grade.uniforms.resolution=u.resolution
  const output=new OutputPass()
  const aa=new ShaderPass(FXAAShader)
  for(let p of [render,air,temporal,bloom,grade,output,aa])composer.addPass(p)
  return {composer,air,temporal,bloom,grade,aa,resize(w,h){composer.setSize(w,h);aa.material.uniforms.resolution.value.set(1/w,1/h)}}
}

