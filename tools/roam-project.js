import {WebGLRenderer, RawShaderMaterial, Texture, Vector2, Vector3, Mesh, Scene,
        PlaneGeometry, OrthographicCamera, GLSL3, RepeatWrapping, ClampToEdgeWrapping,
        LinearMipmapLinearFilter, LinearFilter, NoColorSpace} from 'three'

export const radians=Math.PI/180
export const clamp=(x,min,max)=>Math.max(min,Math.min(max,x))
export const wrap=x=>((x+180)%360+360)%360-180
export function viewBasis(yaw,pitch,fov,aspect,margin=0){
  const a=yaw*radians,p=pitch*radians,c=Math.cos(a),s=Math.sin(a),k=Math.cos(p),j=Math.sin(p)
  const scale=Math.tan(fov*radians/2)
  return {
    front:new Vector3(s*k,c*k,j),
    right:new Vector3(c,-s,0).multiplyScalar(scale*aspect),
    up:new Vector3(-s*j,-c*j,k).multiplyScalar(scale),
    offset:margin
  }
}
export function at(b,x,y){
  const v=b.front.clone().addScaledVector(b.right,x).addScaledVector(b.up,y-b.offset)
  return [Math.atan2(v.x,v.y)/radians,Math.atan2(v.z,Math.hypot(v.x,v.y))/radians]
}
const vert=`
precision highp float;
in vec3 position;
out vec2 ndc;
void main(){
  ndc=position.xy;
  gl_Position=vec4(position.xy,0.,1.);
}
`
const frag=`
precision highp float;
precision highp sampler2D;
uniform sampler2D light;
uniform vec3 front;
uniform vec3 right;
uniform vec3 up;
uniform float margin;
in vec2 ndc;
out vec4 colour;
const float PI=3.141592653589793;
void main(){
  vec3 dir=normalize(front+right*ndc.x+up*(ndc.y-margin));
  float u=atan(dir.x,dir.y+1e-13)/(2.*PI)+.5;
  float v=.5-atan(dir.z,length(dir.xy))/PI;
  vec2 st=vec2(u,v);
  vec2 dx=dFdx(st),dy=dFdy(st);
  dx.x-=floor(dx.x+.5);
  dy.x-=floor(dy.x+.5);
  colour=textureGrad(light,st,dx,dy);
  colour.a=1.;
}
`
export function gpu(canvas,context){
  const renderer=new WebGLRenderer({canvas,context,alpha:false,antialias:false,powerPreference:'low-power',preserveDrawingBuffer:true})
  renderer.setClearColor(0x080d15,1)
  const scene=new Scene(),camera=new OrthographicCamera(-1,1,1,-1,0,1)
  const uniforms={light:{value:null},front:{value:new Vector3()},right:{value:new Vector3()},up:{value:new Vector3()},margin:{value:0}}
  const material=new RawShaderMaterial({glslVersion:GLSL3,vertexShader:vert,fragmentShader:frag,uniforms,depthTest:false,depthWrite:false})
  const surface=new Mesh(new PlaneGeometry(2,2),material);surface.frustumCulled=false;scene.add(surface)
  let failed=false,tex=null
  renderer.debug.onShaderError=()=>{failed=true}
  function clear(){
    tex?.dispose()
    tex=null;uniforms.light.value=null
  }
  return {
    kind:'webgl2',max:renderer.capabilities.maxTextureSize,
    resize(w,h,dpr){
      const d=Math.min(2.5,Math.min(5120/Math.max(w,h),Math.sqrt(12582912/(w*h))),dpr)
      const a=Math.round(w*d),b=Math.round(h*d)
      if(canvas.width!==a||canvas.height!==b)renderer.setSize(a,b,false)
    },
    upload(img){
      const t=new Texture(img)
      t.wrapS=RepeatWrapping;t.wrapT=ClampToEdgeWrapping
      t.colorSpace=NoColorSpace;t.flipY=false;t.generateMipmaps=true
      t.minFilter=LinearMipmapLinearFilter;t.magFilter=LinearFilter
      t.anisotropy=Math.min(4,renderer.capabilities.getMaxAnisotropy());t.needsUpdate=true
      const old=tex
      renderer.initTexture(t)
      if(context.getError()!==context.NO_ERROR){t.dispose();throw new Error('全景纹理上传失败')}
      tex=t;uniforms.light.value=t
      old?.dispose()
    },
    draw(b){
      if(!tex||context.isContextLost())return
      for(const k of ['front','right','up'])uniforms[k].value.copy(b[k])
      uniforms.margin.value=b.offset
      renderer.render(scene,camera)
      if(failed)throw new Error('全景投影着色器不可用')
    },
    clear,
    close(){
      clear();surface.geometry.dispose();material.dispose()
      renderer.dispose()
    }
  }
}

// 无 WebGL 2 时保留同一投影、姿态和导航，降低重采样尺寸。
export function software(canvas){
  const cx=canvas.getContext('2d',{alpha:false})
  if(!cx)throw new Error('此设备无法绘制全景')
  let pixels=null,w=0,h=0,image=null
  return {
    kind:'canvas',max:3072,
    resize(a,b){
      const d=Math.min(1,1200/Math.max(a,b))
      const width=Math.max(2,Math.round(a*d)),height=Math.max(2,Math.round(b*d))
      if(!image||canvas.width!==width||canvas.height!==height){
        canvas.width=width;canvas.height=height
        image=cx.createImageData(width,height)
      }
    },
    upload(img){
      let off=document.createElement('canvas')
      w=off.width=img.width;h=off.height=img.height
      const o=off.getContext('2d',{alpha:false,willReadFrequently:true})
      o.drawImage(img,0,0,w,h)
      pixels=o.getImageData(0,0,w,h).data
      off.width=1;off.height=1;off=null
    },
    draw(b){
      if(!pixels||!image)return
      const {width:W,height:H,data:q}=image
      const {front:f,right:r,up:u}=b
      const dx=2*r.x/W,dy=2*r.y/W,dz=2*r.z/W
      const sx=(1/W-1)
      for(let k=0,index=0;k<H;k++){
        const t=1-(2*k+1)/H-b.offset
        let x=f.x+t*u.x+sx*r.x,y=f.y+t*u.y+sx*r.y,z=f.z+t*u.z+sx*r.z
        for(let j=0;j<W;j++,index+=4,x+=dx,y+=dy,z+=dz){
          const s=(.5+Math.atan2(x,y)/(2*Math.PI))*w-.5
          const v=clamp((.5-Math.atan2(z,Math.sqrt(x*x+y*y))/Math.PI)*h-.5,0,h-1)
          const is=Math.floor(s),iy=Math.floor(v)
          const fx=s-is,fy=v-iy
          const i=(is+w)%w,l=(i+1)%w,ly=Math.min(h-1,iy+1)
          const a=(iy*w+i)*4,bb=(iy*w+l)*4,c=(ly*w+i)*4,d=(ly*w+l)*4
          for(let ch=0;ch<3;ch++){
            q[index+ch]=((1-fx)*pixels[a+ch]+fx*pixels[bb+ch])*(1-fy)+((1-fx)*pixels[c+ch]+fx*pixels[d+ch])*fy
          }
          q[index+3]=255
        }
      }
      cx.putImageData(image,0,0)
    },
    clear(){pixels=null},
    close(){pixels=null;image=null}
  }
}
