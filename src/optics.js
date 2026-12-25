import * as T from 'three'
import {ShaderPass} from 'three/addons/postprocessing/ShaderPass.js'
import {sequencing} from './illumination.js'

// 在线性光空间估算薄雾散射。视深和局部灯光场来自正在观看的三维场景。
export function aerial(camera,u){
  const pass=new ShaderPass({
    uniforms:{subframe:{value:0},tDiffuse:{value:null},tDepth:{value:null},nearFar:{value:new T.Vector2(camera.near,camera.far)},
      invProj:{value:null},eye:{value:null},fogGain:{value:1},aoGain:{value:1},focus:{value:0},aperture:{value:0}},
    vertexShader:`varying vec2 st;
      void main(){
        st=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
      }`,
    fragmentShader:`
      varying vec2 st;
      uniform vec2 resolution;
      uniform sampler2D tDiffuse,tDepth;
      uniform vec2 nearFar;
      uniform mat4 invProj,eye;
      uniform highp sampler3D field;
      uniform highp sampler3D cityField;
      uniform float aoGain,fogGain,focus,aperture,subframe;
      ${sequencing}
      float zAt(vec2 p){
        float d=texture2D(tDepth,p).x;
        return nearFar.x*nearFar.y/(nearFar.y-d*(nearFar.y-nearFar.x));
      }
      vec3 ray(vec2 uv){
        return (invProj*vec4(uv*2.-1.,1.,1.)).xyz;
      }
      vec3 xyz(vec2 uv){return ray(uv)*zAt(uv);}
      vec3 shortEdge(vec3 a,vec3 b){return dot(a,a)<dot(b,b)?a:b;}
      float phi(vec2 uv){
        return fract(52.9829189*fract(dot(uv,vec2(.06711056,.00583715))));
      }
      float ambientOcclusion(vec3 P,float jitter){
        if(P.z< -119.)return 0.;
        vec2 dp=1./resolution;
        vec2 x=vec2(dp.x,0.),y=vec2(0.,dp.y);
        vec3 a=shortEdge(xyz(st+x)-P,P-xyz(st-x));
        vec3 b=shortEdge(xyz(st+y)-P,P-xyz(st-y));
        vec3 n=cross(a,b);
        n*=inversesqrt(max(1.e-12,dot(n,n)));
        float z=abs(P.z);
        float r=clamp(.137+z*.017,.146,1.31);
        float scale=min(28.,.5*r*resolution.y/(z*invProj[1][1]));
        float occ=0.;
        vec2 walk=vec2(cos(jitter*6.283),sin(jitter*6.283));
        for(int i=0;i<13;i++){
          float rad=(.36+float(i))/13.;
          vec3 diff=xyz(st+walk*dp*(1.25+scale*rad*rad))-P;
          float d=length(diff);
          float cosine=dot(n,diff)/max(.0001,d);
          occ+=max(0.,cosine-.116)*(1.-smoothstep(.12,1.13,d/r));
          walk=mat2(-.737369,.67549,-.67549,-.737369)*walk;
        }
        return min(.74,occ*.146);
      }
      vec3 haze(vec3 P,float jitter){
        vec3 ray=(eye*vec4(P,0.)).xyz;
        float dist=min(109.,length(ray));
        vec3 dir=normalize(ray);
        vec3 origin=eye[3].xyz;
        vec3 sum=vec3(0.);
        float stepSize=dist/13.;
        for(int i=0;i<13;i++){
          float t=(float(i)+jitter)*stepSize;
          vec3 w=origin+dir*t;
          vec3 box=(w+vec3(48.5,2.5,32.5))/vec3(96.,64.,104.);
          vec3 edge=abs(box-.5);
          float inside=1.-smoothstep(.476,.51,max(edge.x,max(edge.y,edge.z)));
          vec3 lamp=texture(field,box).rgb;
          vec3 street=texture(cityField,box).rgb;
          sum+=inside*(lamp*lamp*ambience(w)+street*street*.52*power);
        }
        return sum*stepSize*vec3(.0304,.0326,.0368);
      }
      vec3 depthBlur(float z,vec3 raw,float jitter){
        if(aperture<.001)return raw;
        float coc=min(12.,abs(1.-focus/max(.35,z))*aperture)*resolution.y/1080.;
        if(coc<.69)return raw;
        vec3 sum=raw;
        float weight=1.;
        for(int i=0;i<20;i++){
          float a=float(i)*2.39996+jitter;
          float r=sqrt((float(i)+.5)/20.)*coc;
          vec2 other=st+vec2(cos(a),sin(a))*r/resolution;
          float d=zAt(other);
          float useIt=1.-smoothstep(.06,.42,max(.0,(z-d)/z));
          vec3 color=texture2D(tDiffuse,other).rgb;
          float gain=useIt*(1.+.196*min(5.,dot(color,vec3(.21,.71,.08))));
          sum+=color*gain;weight+=gain;
        }
        return sum/weight;
      }
      void main(){
        vec3 P=xyz(st);
        float jitter=fract(phi(gl_FragCoord.xy)+subframe*.618033989);
        vec3 raw=depthBlur(-P.z,texture2D(tDiffuse,st).rgb,jitter);
        float br=dot(raw,vec3(.23,.71,.06));
        float occlusion=ambientOcclusion(P,jitter)*aoGain;
        vec3 c=raw*(1.-occlusion*(1.-smoothstep(.31,1.78,br)));
        c+=haze(P,fract(jitter*83.301+1.17))*fogGain;
        gl_FragColor=vec4(c,1.);
      }`
  })
  Object.assign(pass.uniforms,u)
  pass.uniforms.invProj.value=camera.projectionMatrixInverse
  pass.uniforms.eye.value=camera.matrixWorld
  const render=pass.render
  pass.render=function(r,w,read,dt,mask){
    pass.uniforms.tDepth.value=read.depthTexture
    render.call(this,r,w,read,dt,mask)
  }
  return pass
}
