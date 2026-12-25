import * as T from 'three'
import {sequencing} from './illumination.js'
import {glints} from './gilding.js'
import {microRelief} from './lanterns.js'
import {boundMembers} from './volumes.js'

// 模块的轴向和缩放来自建模时的檐线，复用同一屋面时先套用建筑本身的变换。
const toWorld=(p)=>new T.Matrix4().set(p[0],p[2],-p[1],p[3],p[8],p[10],-p[9],p[11],-p[4],-p[6],p[5],-p[7],0,0,0,1)
const levels={
  Lamp:[.16,.006,.018,.054],
  End:[.277,.0053,.017,.061],
  Rafter:[.387,.0097,.024,.078],
  Chime:[1.96,.0065,.053,.162],
  Kiss:[1.444,.0046,.044,.127],
  Gong:[1.67,.016,.083,.219],
  Ridge:[.42,.006,.027,.089],
  Crown:[1.53,.0024,.041,.129]
}
function surface(u){
  const m=new T.MeshStandardMaterial({vertexColors:true,side:T.DoubleSide})
  m.name='GildedEaves'
  m.customProgramCacheKey=()=>'eave-members'
  const outputs=`
    varying vec3 vRoom;
    varying vec3 vBlock;
    varying vec4 vFinish;
    varying float firedClay;
  `
  m.onBeforeCompile=sh=>{
    Object.assign(sh.uniforms,u)
    sh.vertexShader=outputs+`
      attribute vec4 finish;
      attribute float paper;
    `+sh.vertexShader.replace('#include <project_vertex>',`
      #include <project_vertex>
      vRoom=(modelMatrix*instanceMatrix*vec4(transformed,1.)).xyz;
      vFinish=finish;vBlock=position;firedClay=paper;
    `)
    sh.fragmentShader=outputs+sequencing+microRelief+glints+`
      uniform highp sampler3D field;
      uniform highp sampler3D cityField;
      uniform sampler2D fired;
    `+sh.fragmentShader.replace('#include <color_fragment>',`
      #include <color_fragment>
      vec2 firedUV=vBlock.xy+vec2(.373,.711)*vBlock.z+vRoom.xz*.281;
      vec3 detail=texture2D(fired,1.766*firedUV).rgb;
      float variation=1.-smoothstep(8.,27.,length(vViewPosition));
      float ao=gl_FrontFacing?vFinish.x:vFinish.y;
      float visibleArea=.18+.82*(1.-ao)*(1.-.31*ao);
      float candle=ambience(vRoom);
      diffuseColor.rgb*=1.+variation*(.37*(detail.g-.5)+.168*(detail.b-.51));
    `).replace('#include <roughnessmap_fragment>',`
      float roughnessFactor=clamp(vFinish.z+variation*.261*(.5-detail.b),.145,.841);
    `).replace('#include <metalnessmap_fragment>',`
      float metalnessFactor=vFinish.w;
    `).replace('#include <normal_fragment_maps>',`
      #include <normal_fragment_maps>
      normal=brushedNormal(-vViewPosition,normal,detail.r,.00194*variation);
    `).replace('#include <emissivemap_fragment>',`
      totalEmissiveRadiance=diffuseColor.rgb*candle*(.034+.122*vFinish.w);
    `).replace('#include <lights_fragment_maps>',`
      #include <lights_fragment_maps>
      vec3 p=(vRoom+vec3(48.5,2.5,32.5))/vec3(96.,64.,104.);
      vec3 a=texture(field,p).rgb;
      vec3 b=texture(cityField,p).rgb;
      vec3 light=(a*a*candle+b*b*power*.63)*11.9;
      vec3 worldN=inverseTransformDirection(normal,viewMatrix);
      float turn=pow(1.-max(0.,dot(normal,normalize(vViewPosition))),2.81);
      float oil=clamp(.62-.43*worldN.y,.08,1.);
      irradiance+=light+vec3(.109,.136,.18)+vec3(.87,.427,.143)*oil*candle;
      radiance+=turn*(vec3(.094,.177,.312)+vec3(.617,.303,.116)*candle)+.18*light;
    `).replace('#include <aomap_fragment>',`
      #include <aomap_fragment>
      vec3 glint=festivalGlints(normal,vViewPosition,roughnessFactor,metalnessFactor,diffuseColor.rgb,candle);
      reflectedLight.indirectSpecular+=glint*(.291+.709*variation)*mix(.763,.443,firedClay);
      reflectedLight.indirectDiffuse*=visibleArea;
      reflectedLight.indirectSpecular*=visibleArea;
      reflectedLight.directDiffuse*=mix(.55,1.,visibleArea);
      reflectedLight.directSpecular*=mix(.42,1.,visibleArea);
    `)
  }
  return m
}
const shared=new Map()
export function assembleEaves(group,info,kit,u,geometry){
  if(!info.eaves)return
  const byName=new Map(),mat=surface(u)
  for(const cells of Object.values(info.eaves)){
    const layouts=cells.locations.map(toWorld)
    for(const [kind,local] of Object.entries(cells.joints)){
      if(!byName.has(kind))byName.set(kind,[])
      const list=byName.get(kind)
      const source=local.map(toWorld)
      for(const layout of layouts)for(const pose of source){
        const matrix=new T.Matrix4().multiplyMatrices(layout,pose)
        const center=new T.Vector3().setFromMatrixPosition(matrix)
        const r=levels[kind][0]*matrix.getMaxScaleOnAxis()
        list.push({matrix,center,r,tier:-1})
      }
    }
  }
  const batches=[]
  for(const [kind,items] of byName){
    const layers=[]
    for(let j=0;j<3;j++){
      const name='Eave_'+kind+'_'+j
      if(!shared.has(name)){
        const entry=kit.getObjectByName(name)
        if(!entry)throw new Error('找不到檐口构件 '+name)
        shared.set(name,geometry(entry,true))
      }
      const o=new T.InstancedMesh(shared.get(name),mat,items.length)
      o.count=0;o.name=name;o.frustumCulled=false;o.receiveShadow=true
      o.instanceMatrix.setUsage(T.DynamicDrawUsage)
      group.add(o);layers.push(o)
    }
    boundMembers(layers,items)
    const spans=[]
    // 相邻构件以相同的檐线顺序存储，整段在镜头外时不再逐一投影。
    for(let i=0;i<items.length;i+=32){
      const members=items.slice(i,i+32),bounds=new T.Sphere()
      for(const part of members)bounds.union(part.bounds)
      spans.push({members,bounds,active:false})
    }
    batches.push({layers,items,spans,thresholds:levels[kind]})
  }
  const tmp=new T.Vector3(),previous=new T.Matrix4(),proj=new T.Matrix4()
  let lastHeight=0,lastMirror=null
  return (camera,clip)=>{
    const h=u.resolution.value.y
    proj.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse)
    if(previous.equals(proj)&&lastHeight===h&&lastMirror===clip?.key)return
    lastMirror=clip?.key
    lastHeight=h;previous.copy(proj)
    const f=camera.projectionMatrix.elements[5],a=camera.aspect
    const sizeFactor=T.MathUtils.clamp(h/1100,.87,1.53)*.5
    for(const {layers,items,spans,thresholds:[,low,mid,high]} of batches){
      let dirty=false
      for(const span of spans){
        if(clip&&!clip.direct(span.bounds)){
          if(span.active){
            for(const item of span.members)if(item.tier>=0){item.tier=-1;dirty=true}
            span.active=false
          }
          continue
        }
        span.active=true
        for(const item of span.members){
          const {center,r,tier}=item
          tmp.copy(center).applyMatrix4(camera.matrixWorldInverse)
          const z=-tmp.z,half=Math.max(0,z)/f
          const visible=clip?clip.direct(item.bounds):z>-r*4&&Math.abs(tmp.x)<half*a+r*4.2&&Math.abs(tmp.y)<half+r*4.2
          const size=visible?r*sizeFactor/Math.max(half,.0001):0
          const next=size>high*(tier===2?.863:1)?2:size>mid*(tier>=1?.873:1)?1:size>low*(tier>=0?.812:1)?0:-1
          if(tier!==next){item.tier=next;dirty=true}
        }
      }
      if(!dirty)continue
      for(const o of layers)o.count=0
      for(const {tier,matrix} of items)if(tier>=0){
        const o=layers[tier]
        o.setMatrixAt(o.count++,matrix)
      }
      for(const o of layers)if(o.count){
        o.instanceMatrix.clearUpdateRanges()
        o.instanceMatrix.addUpdateRange(0,o.count*16);o.instanceMatrix.needsUpdate=true
      }
    }
  }
}
