import * as T from 'three'
import {glints} from './gilding.js'
import {sequencing} from './illumination.js'
import {boundMembers} from './volumes.js'

const papers=[0xff3a0d,0xffd07a,0xff8322].map(c=>new T.Color(c))
const shared=new Map()
function orderOf(name,x,y,route,part){
  if(name==='city')return -1
  if(!part)route=Math.abs(x)/40+y*.008
  return T.MathUtils.clamp(route,0,1)
}
// 用屏幕微分求世界长度下的起伏量，避免纱面在斜视或缩小时闪烁。
export const microRelief=`
  vec3 brushedNormal(vec3 P,vec3 N,float height,float amount) {
    vec3 s=dFdx(P),t=dFdy(P);
    vec3 tu=cross(t,N),tv=cross(N,s);
    float det=dot(s,tu);
    vec3 gradient=(tu*dFdx(height)+tv*dFdy(height))*sign(det)/max(1.e-12,abs(det));
    return normalize(N-amount*gradient*inversesqrt(1.+6.*amount*amount*dot(gradient,gradient)));
  }
`
function lanternMaterial(u){
  const mat=new T.MeshStandardMaterial({vertexColors:true,side:T.DoubleSide})
  mat.name='PaintedLantern'
  mat.customProgramCacheKey=()=>'painted-lantern'
  mat.onBeforeCompile=sh=>{
    Object.assign(sh.uniforms,u)
    const shared=`
      varying vec3 lampPos;
      varying vec3 vRoom;
      varying vec4 vFinish;
      varying vec2 printUV;
      varying vec4 vLight;
      varying vec4 vDye;
    `
    sh.vertexShader=shared+`
      attribute vec4 finish;
      attribute float paper;
      attribute vec2 inkUV;
      attribute vec4 dye;
      attribute float order;
      uniform float clock;
    `+sh.vertexShader.replace('#include <begin_vertex>',`
      #include <begin_vertex>
      float seed=instanceMatrix[3].x*1.87+instanceMatrix[3].z*1.16;
      float r=length(instanceMatrix[0].xyz);
      float fall=smoothstep(1.432,2.33,-position.y);
      transformed.xz+=fall*fall*vec2(.046*sin(clock*1.526+seed),.032*cos(clock*1.12+.891*seed));
      vLight=vec4(paper,order,seed,r);
      lampPos=position;
      vDye=dye;
      printUV=inkUV;
      vFinish=finish;
      vRoom=(modelMatrix*instanceMatrix*vec4(transformed,1.)).xyz;
    `)
    sh.fragmentShader=shared+sequencing+glints+microRelief+`
      uniform float clock;
      uniform highp sampler3D field;
      uniform highp sampler3D cityField;
      uniform sampler2D paintedPaper;
      uniform sampler2D loom;
      uniform sampler2D fired;
    `+sh.fragmentShader.replace('#include <color_fragment>',`
      #include <color_fragment>
      float paper=vLight.x;
      float distanceToEye=length(vViewPosition);
      float sewn=1.-smoothstep(6.,21.,distanceToEye);
      float seed=vLight.z;
      float h=clamp(1.-abs(lampPos.y),0.,1.);
      vec2 printPoint=vec2(fract(printUV.x+vDye.w),printUV.y);
      vec2 naturalUV=vec2(printUV.x*1.48,printUV.y*2.17);
      vec3 fiber=texture2D(loom,naturalUV).rgb;
      vec3 paperTex=texture2D(paintedPaper,printPoint).rgb;
      vec3 printColor=clamp(paperTex*vec3(1.12,1.24,1.64),vec3(.021),vec3(1.));
      vec3 drawing=mix(vec3(1.),printColor,.938-.31*smoothstep(5.,42.,distanceToEye));
      vec3 tones=texture2D(fired,(lampPos.xy+vec2(.418,.139)*lampPos.z)*1.091).rgb;
      float forge=1.+sewn*(.32*(tones.g-.5)+.16*(tones.b-.5));
      diffuseColor.rgb=mix(diffuseColor.rgb*forge,vDye.rgb*drawing*(.919+.164*fiber.b),paper);
      float ao=gl_FrontFacing?vFinish.x:vFinish.y;
      float coverage=max(.0,1.-ao);
      float sweep=(vLight.y<-.5?.691:kindle(vLight.y,.042))*power;
    `).replace('#include <roughnessmap_fragment>',`
      float roughnessFactor=clamp(vFinish.z+sewn*.183*(.52-mix(tones.r,fiber.r,paper)),.137,.871);
    `).replace('#include <metalnessmap_fragment>',`
      float metalnessFactor=vFinish.w;
    `).replace('#include <normal_fragment_maps>',`
      #include <normal_fragment_maps>
      normal=brushedNormal(-vViewPosition,normal,mix(tones.r,fiber.r,paper),vLight.w*sewn*mix(.00138,.00288,paper));
    `).replace('#include <emissivemap_fragment>',`
      float cosine=max(.0,dot(normal,normalize(vViewPosition)));
      float edgeLamp=pow(1.-cosine,2.8);
      float center=pow(cosine,1.77);
      float rib=pow(.5+.5*cos(lampPos.y*84.162),8.);
      float flicker=.93+.036*sin(clock*3.189+seed)+.029*sin(clock*5.82-seed*1.871);
      float lampFlux=flicker*sweep;
      float limb=.301+1.29*center*(.41+.72*h);
      float fibers=1.+sewn*(.631*(fiber.g-.51)+.273*(fiber.b-.509));
      float line=1.-.112*pow(.5+.5*cos(lampPos.y*6.),21.);
      float transmission=(.73+.27*coverage)*fibers*(1.071-.157*rib*sewn)*line;
      vec3 radiancePaper=pow(vDye.rgb,vec3(1.12))*drawing*limb*transmission;
      radiancePaper*=mix(vec3(1.06,1.02,1.),vec3(.97,.683,.48),smoothstep(.41,1.12,abs(lampPos.y)));
      totalEmissiveRadiance=lampFlux*(paper*(radiancePaper*2.542+vec3(.36,.121,.021)*pow(center*h,2.5)*drawing)
        +(1.-paper)*diffuseColor.rgb*(.13+.357*vFinish.w+.247*edgeLamp));
    `).replace('#include <lights_fragment_maps>',`
      #include <lights_fragment_maps>
      vec3 pos=(vRoom+vec3(48.5,2.5,32.5))/vec3(96.,64.,104.);
      vec3 a=texture(field,pos).rgb;
      vec3 b=texture(cityField,pos).rgb;
      irradiance+=(a*a*ambience(vRoom)+b*b*.68*power)*11.6+vec3(.097,.105,.15);
      vec3 viewN=inverseTransformDirection(normal,viewMatrix);
      float fromStage=max(0.,dot(viewN,normalize(vec3(0.,13.,0.)-vRoom)));
      float warm=exp(-.026*max(0.,vRoom.z-10.));
      irradiance+=vec3(.87,.367,.113)*warm*(fromStage+.19)*ambience(vRoom);
      vec3 softLight=mix(vec3(1.,.331,.097),vDye.rgb,.386);
      irradiance+=softLight*lampFlux*(.31+1.826*(1.-paper))*(.84+.86*h);
      radiance+=edgeLamp*(vec3(.142,.254,.413)+vec3(1.36,.561,.184)*fromStage*warm*ambience(vRoom));
      radiance+=softLight*(.51+edgeLamp)*lampFlux;
    `).replace('#include <aomap_fragment>',`
      #include <aomap_fragment>
      float visibility=.17+.83*coverage*(1.-.36*ao);
      reflectedLight.indirectSpecular+=(1.-paper)*festivalGlints(normal,vViewPosition,roughnessFactor,metalnessFactor,diffuseColor.rgb,lampFlux)*(.51+.49*sewn);
      reflectedLight.indirectDiffuse*=visibility;
      reflectedLight.indirectSpecular*=visibility;
      reflectedLight.directDiffuse*=mix(.45,1.,visibility);
      reflectedLight.directSpecular*=mix(.51,1.,visibility);
      // 绢本漫反射的高亮随纤维散开，灯内画心在邻近点光下保留墨线。
      vec3 through=reflectedLight.directDiffuse;
      reflectedLight.directDiffuse=mix(through,through/(1.+through*.534),paper*sewn);
      reflectedLight.directSpecular*=1.-.821*paper*sewn;
      reflectedLight.indirectSpecular*=1.-.449*paper*sewn;
    `).replace('#include <opaque_fragment>',`
      // 只在看清灯衣的距离压缩高亮。墨迹与素绢按各自的透射率衰减，金边保留原有的镜面光。
      float inspectPaper=paper*sewn*(1.-smoothstep(7.,18.,distanceToEye/max(.05,vLight.w)));
      float luminance=dot(outgoingLight,vec3(.2126,.7152,.0722));
      float excess=max(0.,luminance-1.23);
      float knee=excess-excess/(1.+.42*excess);
      float opacityInk=1.-dot(drawing,vec3(.27,.58,.15));
      float screenGain=1.-.915*knee/max(.001,luminance);
      screenGain*=1.-.51*opacityInk*smoothstep(.42,2.19,luminance);
      screenGain*=1.+.175*(fiber.g-.5);
      outgoingLight*=mix(1.,screenGain,inspectPaper);
      #include <opaque_fragment>
    `)
  }
  return mat
}

export function assembleLanterns(group,source,kit,u,scene,geometry,seated=[]){
  if(!source.length)return null
  const map=new Map(),tmp=new T.Object3D(),material=lanternMaterial(u)
  const seatedIds=new Set(seated)
  for(const [i,[x,y,z,r,style,kind,route,part]] of source.entries()){
    const key=(seatedIds.has(i)?'Seat_':'Lantern_')+style+'_'+0+'_'
    if(!map.has(key))map.set(key,[])
    tmp.position.set(x,y,z);tmp.rotation.y=x*.132;tmp.scale.setScalar(r);tmp.updateMatrix()
    map.get(key).push({center:tmp.position.clone(),matrix:tmp.matrix.clone(),r,kind,order:orderOf(scene,x,y,route,part),level:0})
  }
  function place(o,item){
    const {matrix,kind,order}=item,c=papers[kind],idx=o.count++
    o.setMatrixAt(idx,matrix)
    o.geometry.attributes.order.setX(idx,order)
    o.geometry.attributes.dye.setXYZW(idx,c.r,c.g,c.b,.5*(kind%2))
  }
  const layers=[]
  for(const [key,items] of map){
    const tier=[]
    for(let j=0;j<=3;j++){
      const name=key+j,entry=kit.getObjectByName(name)
      if(!entry)throw new Error('缺少灯彩原型 '+name)
      if(!shared.has(name))shared.set(name,geometry(entry,true))
      const src=shared.get(name),g=new T.BufferGeometry()
      // 同一灯架只占一份顶点缓冲。每一景独立更新灯序、染色及位置。
      for(const [k,a] of Object.entries(src.attributes))g.setAttribute(k,a)
      g.setIndex(src.index)
      g.setAttribute('dye',new T.InstancedBufferAttribute(new Float32Array(4*items.length),4).setUsage(T.DynamicDrawUsage))
      g.setAttribute('order',new T.InstancedBufferAttribute(new Float32Array(items.length),1).setUsage(T.DynamicDrawUsage))
      const o=new T.InstancedMesh(g,material,items.length)
      o.name=name;o.count=0;o.receiveShadow=true;o.frustumCulled=false
      o.instanceMatrix.setUsage(T.DynamicDrawUsage)
      group.add(o);tier.push(o)
    }
    for(const item of items)place(tier[0],item)
    boundMembers(tier,items,.083)
    layers.push({items,tier})
  }
  const p=new T.Vector3(),last=new T.Matrix4(),projection=new T.Matrix4()
  let lastHeight=-1,lastMirror=null
  return (cam,clip)=>{
    const height=u.resolution.value.y
    projection.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse)
    if(last.equals(projection)&&lastHeight===height&&lastMirror===clip?.key)return
    lastMirror=clip?.key
    last.copy(projection);lastHeight=height
    const f=cam.projectionMatrix.elements[5],a=cam.aspect
    const factor=T.MathUtils.clamp(height/1070,.835,1.55)
    for(const {tier,items} of layers){
      let change=false
      for(const item of items){
        p.copy(item.center).applyMatrix4(cam.matrixWorldInverse)
        const d=-p.z,half=Math.max(0,d)/f,{r,level}=item
        const on=clip?clip.direct(item.bounds):d>-2*r&&Math.abs(p.x)<half*a+2.46*r&&Math.abs(p.y)<half+2.63*r
        const size=on?r*factor/Math.max(.001,half):0
        const next=clip&&!on&&!clip.reflected(item.bounds)?-1:size>(level===3?.142:.169)?3:size>(level>=2?.049:.058)?2:size>(level>=1?.018:.022)?1:0
        if(level!==next){item.level=next;change=true}
      }
      if(!change)continue
      for(const o of tier)o.count=0
      for(const item of items)if(item.level>=0)place(tier[item.level],item)
      for(const o of tier)if(o.count)for(const a of [o.instanceMatrix,o.geometry.attributes.order,o.geometry.attributes.dye]){
        a.clearUpdateRanges();a.addUpdateRange(0,a.itemSize*o.count);a.needsUpdate=true
      }
    }
  }
}
