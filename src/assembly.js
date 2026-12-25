import * as T from 'three'
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js'
import {vector} from './data.js'
import {assembleEaves} from './eaves.js'
import {assembleLanterns} from './lanterns.js'
import {detailLamps} from './dragon-lamps.js'
import {glowFade} from './array-lights.js'
import {sequencing,strength} from './illumination.js'

const palette=[0xff8629,0xffda88,0xff3e0c,0x70eafa,0xfffbec,0xff7795].map(x=>new T.Color(x))
const magic=new T.Object3D()
function prototypeGeometry(entry,lamp=false){
  const parts=[]
  entry.traverse(o=>{
    if(!o.isMesh)return
    const geo=o.geometry,pos=geo.attributes.position,normal=geo.attributes.normal,c=o.material.color
    const v=[],n=[],f=[],color=[],em=[],printed=[],finish=[],b=new T.Vector3()
    const rot=new T.Matrix3().getNormalMatrix(o.matrixWorld)
    const paper=o.material.name.startsWith('paper')
    const relief=geo.attributes._relief
    const silk=o.material.name==='kasaya'
    const specular=lamp||relief?o.material.metalness:0
    for(let i=0;i<pos.count;i++){
      b.fromBufferAttribute(pos,i).applyMatrix4(o.matrixWorld)
      v.push(b.x,b.y,b.z)
      b.fromBufferAttribute(normal,i).applyNormalMatrix(rot)
      n.push(b.x,b.y,b.z)
      color.push(c.r,c.g,c.b)
      em.push(paper||o.material.name.startsWith("kiln")?1:0)
      finish.push(relief?.getX(i)||0,relief?.getY(i)||0,lamp?o.material.roughness:Number(silk),specular||0)
      const uv=geo.attributes.uv
      printed.push(uv?uv.getX(i):.25,uv?uv.getY(i):.25)
    }
    const g=new T.BufferGeometry()
    g.setAttribute('position',new T.Float32BufferAttribute(v,3))
    g.setAttribute('normal',new T.Float32BufferAttribute(n,3))
    g.setAttribute('color',new T.Float32BufferAttribute(color,3))
    g.setAttribute('paper',new T.Float32BufferAttribute(em,1))
    g.setAttribute('finish',new T.Float32BufferAttribute(finish,4))
    g.setAttribute('inkUV',new T.Float32BufferAttribute(printed,2))
    g.setIndex(geo.index||new T.BufferAttribute(new Uint32Array(pos.count).map((_,i)=>i),1))
    parts.push(g)
  })
  const geo=mergeGeometries(parts)
  for(const g of parts)g.dispose()
  return geo
}
const prototypeCache=new Map()
function kitMaterial(u,street){
  const m=new T.MeshStandardMaterial({vertexColors:true,roughness:.55,side:T.DoubleSide})
  m.customProgramCacheKey=()=>street?"civic":"festive"
  m.onBeforeCompile=sh=>{
    Object.assign(sh.uniforms,u)
    sh.vertexShader=`
      varying vec3 vRoom;
      attribute vec4 finish;
      varying vec4 vFinish;
      attribute vec2 inkUV;
      varying vec2 printUV;
      attribute float order;
      uniform float clock;
    `+sh.vertexShader.replace('#include <begin_vertex>',`
      #include <begin_vertex>
      if(order< -1.5){
        float t=clock*1.41+instanceMatrix[3].x*2.82+instanceMatrix[3].z*.534;
        float a=.012*sin(t)+.008*cos(t*.361);
        transformed.x+=a*max(.0,position.y-.14);
        transformed.z+=.029*cos(t*.65)*smoothstep(.362,1.96,position.y);
        float theta=.161*sin(t*.56)*smoothstep(1.393,1.561,position.y);
        transformed.xz=mat2(cos(theta),-sin(theta),sin(theta),cos(theta))*transformed.xz;
      }
    `).replace('#include <project_vertex>',`
      #include <project_vertex>
      printUV=inkUV;
      vFinish=finish;
      vRoom=(modelMatrix*instanceMatrix*vec4(position,1.)).xyz;
    `)
    sh.fragmentShader=`
      ${sequencing}
      uniform float clock;
      uniform highp sampler3D field;
      uniform highp sampler3D cityField;
      uniform sampler2D brocade;
      varying vec4 vFinish;
      varying vec2 printUV;
      varying vec3 vRoom;
    `+sh.fragmentShader.replace('#include <map_fragment>',`
      #include <map_fragment>
      if(vFinish.z>.5)diffuseColor.rgb*=texture2D(brocade,printUV).rgb;
    `).replace('#include <roughnessmap_fragment>',`
      #include <roughnessmap_fragment>
      roughnessFactor=max(.232,roughnessFactor-.34*vFinish.w-.136*vFinish.z);
    `).replace('#include <metalnessmap_fragment>',`
      #include <metalnessmap_fragment>
      metalnessFactor=vFinish.w;
    `).replace('#include <aomap_fragment>',`
      #include <aomap_fragment>
      float ao=gl_FrontFacing?vFinish.x:vFinish.y;
      float visibility=.162+.838*(1.-ao)*(1.-.28*ao);
      reflectedLight.indirectDiffuse*=visibility;
      reflectedLight.indirectSpecular*=visibility;
      reflectedLight.directDiffuse*=mix(.58,1.,visibility);
      reflectedLight.directSpecular*=mix(.45,1.,visibility);
    `).replace('#include <emissivemap_fragment>',`
      float edgeLamp=pow(1.-clamp(dot(normal,normalize(vViewPosition)),0.,1.),2.8);
      totalEmissiveRadiance=vec3(0.);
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
      radiance+=edgeLamp*(vec3(.126,.22,.38)+vec3(1.36,.561,.184)*fromStage*warm*ambience(vRoom));
    `)
  }
  return m
}
function pin(name,parent,origin,registry){
  const obj=parent.getObjectByName(name)
  if(!obj)return
  const p=new T.Group()
  p.name='pivot_'+name;p.position.copy(vector(origin))
  obj.position.sub(p.position)
  obj.parent.add(p);p.add(obj)
  registry[name]=p;return p
}
import {withRelief} from './relief.js'
export function buildParts(pack,kit,mats,u,sceneName){
  const [model,data,irradiance]=pack
  const group=new T.Group();group.name=sceneName
  const geo=model.clone()
  const registry={}
  geo.traverse(obj=>{
    if(!obj.isMesh)return
    const replacement=mats[obj.material.name]
    if(replacement)obj.material=obj.geometry.attributes._relief?withRelief(replacement):replacement
    obj.receiveShadow=true
    obj.castShadow=sceneName!=='city'
  })
  group.add(geo)
  const info=data.info
  if(info.winch){
    pin('Windlass',geo,info.winch.axle,registry)
    pin('BucketFork',geo,info.winch.hinge,registry)
    for(const item of ['Bucket','Bail','BucketWater'])pin(item,geo,info.winch.bucket,registry)
    pin('CisternWater',geo,[0,20.99,-11.1],registry)
    for(let [name,origin] of info.paper)pin(name,geo,origin,registry)
    for(let [name,origin] of info.ribbons||[])pin(name,geo,origin,registry)
    for(let arm of info.jets)pin('Palm_'+arm.key,geo,arm.pivot,registry)
  }
  for(let [name,origin] of (info.pivots||[]))pin(name,geo,origin,registry)
  const batches=new Map(), im=kitMaterial(u,sceneName==='city')
  function push(id,x,y,z,scale,angle,route=0){
    let template=kit.getObjectByName(id)
    if(!template)return false
    if(!prototypeCache.has(id))prototypeCache.set(id,prototypeGeometry(template))
    magic.position.set(x,y,z);magic.rotation.set(0,angle,0);magic.scale.setScalar(scale)
    magic.updateMatrix()
    if(!batches.has(id))batches.set(id,[])
    batches.get(id).push([magic.matrix.clone(),route])
    return true
  }
  const eaves=assembleEaves(group,info,kit,u,prototypeGeometry)
  const lanterns=assembleLanterns(group,data.lamps,kit,u,sceneName,prototypeGeometry,info.seated)
  for(const [x,y,z,s,a,v] of info.visitors||[])push('Visitor_'+String(v).padStart(2,'0'),x,y,z,s,a,-2)
  // 地图离线采样与交互共享近景网格。实例只重排变换，不交换人物的身份、姿态或服色。
  const actors=[]
  for(const [id,items] of batches){
    function place(name){
      if(!prototypeCache.has(name))prototypeCache.set(name,prototypeGeometry(kit.getObjectByName(name)))
      const g=prototypeCache.get(name).clone()
      g.setAttribute('order',new T.InstancedBufferAttribute(new Float32Array(items.map(v=>v[1])),1))
      const o=new T.InstancedMesh(g,im,items.length)
      o.name=name;o.castShadow=false;o.receiveShadow=true
      items.forEach(([m],i)=>o.setMatrixAt(i,m));o.computeBoundingSphere()
      group.add(o)
      return o
    }
    const near=place(id)
    if(!id.startsWith('Visitor_')||!kit.getObjectByName('Far'+id))continue
    const far=place('Far'+id)
    far.count=0
    near.instanceMatrix.setUsage(T.DynamicDrawUsage)
    far.instanceMatrix.setUsage(T.DynamicDrawUsage)
    const people=items.map(([m])=>{
      const scale=m.getMaxScaleOnAxis()
      const center=new T.Vector3().setFromMatrixPosition(m)
      center.y+=.936*scale
      return {m,center,scale,close:true,bounds:new T.Sphere(center,1.88*scale)}
    })
    actors.push({near,far,people})
  }
  const p=new T.Vector3()
  const candles=sceneName==='song'&&data.info.dragons?detailLamps(group,data.points,palette,u):null
  const eaveIds=[...info.sconces||[],...info.crestFlames||[]]
  const smallFire=eaveIds.length?detailLamps(group,data.points,palette,u,'eave',eaveIds,sceneName==='city'):null
  const reserved=new Set(eaveIds)
  function levels(camera,clip){
    if(!group.visible)return
    candles?.(camera)
    smallFire?.(camera)
    lanterns?.(camera,clip)
    eaves?.(camera,clip)
    if(!actors.length)return
    const f=camera.projectionMatrix.elements[5],a=camera.aspect
    for(const {near,far,people} of actors){
      if(!near.visible)continue
      let dirty=false
      for(const person of people){
        // 以人物在画面中所占高度判断。留出画外缓冲，避免转头或快门抖动引发频繁切换。
        const r=person.scale
        p.copy(person.center).applyMatrix4(camera.matrixWorldInverse)
        const d=-p.z,half=Math.max(0,d)/f
        const direct=!clip||clip.direct(person.bounds)
        const close=direct?d>-2*r&&Math.abs(p.x)<half*a+2.08*r&&Math.abs(p.y)<half+2.08*r&&half<r*(person.close?9.61:8.83):clip.reflected(person.bounds)?false:null
        if(close!==person.close){dirty=true;person.close=close}
      }
      if(!dirty)continue
      near.count=far.count=0
      for(const {m,close} of people){
        if(close===null)continue
        const o=close?near:far
        o.setMatrixAt(o.count++,m)
      }
      near.instanceMatrix.needsUpdate=far.instanceMatrix.needsUpdate=true
    }
  }
  const lamps=points(data.points,u,sceneName,reserved);group.add(lamps)
  const contact=contactShadows(info,sceneName)
  if(contact)group.add(contact)
  const lights=data.lights.map(([x,y,z,k,e,r,main])=>({p:new T.Vector3(x,y,z),k,e,r,main,street:sceneName==="city"}))
  return {group,lights,geo,registry,info,data,irradiance,lamps,levels}
}
export function points(data,u,sceneName,eaveIds){
  const p=[],co=[],sz=[],mode=[],route=[]
  for(let [x,y,z,r,c,seq,part] of data){
    const col=palette[c]
    p.push(x,y,z);co.push(col.r,col.g,col.b);sz.push(r)
    mode.push(eaveIds.has(mode.length)?-1:part);route.push(seq)
  }
  const g=new T.BufferGeometry()
  for(const [name,a,n] of [['position',p,3],['color',co,3],['size',sz,1],['part',mode,1],['order',route,1]])g.setAttribute(name,new T.Float32BufferAttribute(a,n))
  const shader=new T.ShaderMaterial({
    transparent:true,depthWrite:false,blending:T.AdditiveBlending,vertexColors:true,uniforms:u,
    vertexShader:`
      uniform vec2 resolution;
      ${sequencing}
      uniform float clock;
      ${glowFade}
      attribute float size,part,order;
      varying vec3 tint;
      void main(){
        vec4 mv=modelViewMatrix*vec4(position,1.);
        gl_Position=projectionMatrix*mv;
        float pix=size*resolution.y*projectionMatrix[1][1]/max(1.,-mv.z);
        float fire=.91+.155*sin(dot(position,vec3(56.31,-31.22,8.287))+3.143*clock);
        float lum=clamp(pix*1.41,.16,1.);
        if(part>.5&&part<2.5){
          lum*=.62+.46*pow(.5+.5*cos(13.*order-1.522*clock),3.);
          float closeLamp=smoothstep(4.25,9.,pix)*(1.-smoothstep(13.,18.,-mv.z));
          lum*=1.-.696*closeLamp;
          pix*=1.186+.23*closeLamp;
        }
        if(part<-.5){
          float local=smoothstep(4.25,9.,pix)*(1.-smoothstep(13.,18.,-mv.z));
          lum*=1.-.817*local;
          pix*=1.+.369*local;
        }
        if(part>2.5){
          float cover=lightDetail(pix,-mv.z);
          lum*=1.-.772*cover;
          pix*=1.+.211*cover;
        }
        float sequence=part>2.5?order:lampOrder(position);
        if(part>.5&&part<2.5)sequence=.141+.855*order;
        float sweep=${sceneName==='city'?'.721':'kindle(sequence,.025)'};
        if(part>3.5){
          float passAt=mix(sequence,1.-sequence,direction);
          float tip=phase-passAt;
          float streak=exp(-abs(tip)*69.);
          float sparks=pow(.5+.5*sin(position.y*52.+7.*position.x),4.);
          lum*=.607+1.076*streak+.833*streak*sparks;
          pix*=1.+streak*(.531+sparks);
        }
        else if(part>2.5)lum*=.882;
        tint=color*fire*lum*power*sweep*exp(-pow(abs(mv.z)*.0069,2.));
        gl_PointSize=clamp(pix*2.61,2.29,96.);
      }
    `,
    fragmentShader:`
      varying vec3 tint;
      void main(){
        vec2 p=gl_PointCoord*2.-1.;
        float a=dot(p,p);
        if(a>1.)discard;
        gl_FragColor=vec4(tint*(3.46*exp(-25.*a)+.39*exp(-5.8*a)),1.);
      }
    `
  })
  const mesh=new T.Points(g,shader);mesh.renderOrder=3;mesh.name='CandlePoints'
  return mesh
}
export function setLights(parent,u){
  const ambient=new T.HemisphereLight(0x86c4ff,0xf69866,.55)
  const moon=new T.DirectionalLight(0xa2d8ff,2.64);moon.position.set(-43,61,-29)
  moon.castShadow=true
  const cam=moon.shadow.camera
  Object.assign(cam,{left:-35,right:35,top:39,bottom:-39,near:1,far:171})
  moon.shadow.mapSize.set(2048,2048);moon.shadow.normalBias=.061;moon.shadow.bias=-.00016;moon.shadow.radius=2.4
  moon.target.position.set(0,13,0)
  parent.add(ambient,moon,moon.target)
  const set=Array.from({length:10},()=>{
    const l=new T.PointLight(0xffb770,0,14,1.8);parent.add(l);return l
  })
  const cols=[0xff8026,0xffc06e,0x68d6f7,0xff4627]
  return (positions,camera,now)=>{
    const ranked=positions.map(d=>{
      const dist=d.p.distanceToSquared(camera.position)
      const score=d.e*(d.main?1.45:.59)/(.035*dist+4)
      return {d,score}
    }).sort((a,b)=>b.score-a.score)
    set.forEach((l,i)=>{
      const def=ranked[i]?.d
      if(!def){l.intensity=0;return}
      const {p,k,e,r}=def
      const gain=def.street?.756*u.power.value:strength(u,p)
      l.position.copy(p);l.color.set(cols[k]);l.intensity=e*.069*gain*(.95+.032*Math.sin(now*2.27+p.x))
      l.distance=r*4.79+1.
    })
  }
}


function contactShadows(info,sceneName){
  const entries=(info.visitors||[]).map(([x,y,z,r])=>[x,y+.017,z+.067,r*1.284,r*2.008,Math.atan2(x,z)])
  if(sceneName==='song'){
    for(const side of [-1,1]){
      const a=-side*.678
      const foot=(x,depth,w,d)=>{
        const px=side*8.46+x*Math.cos(a)-depth*Math.sin(a)
        const pz=9.67-x*Math.sin(a)-depth*Math.cos(a)
        entries.push([px,1.368,pz,w,d,a])
      }
      foot(0,0,6.717,7.125)
      if(side===1){
        for(const [x,y] of [[.14,.047],[-.575,.918],[.144,1.676],[-.125,-1.45]])foot(x,y,1.136,1.44)
      }else for(const i of [-1,1]){
        foot(i*.641,-1.49,1.698,2.287)
        foot(i*.72,.79,1.698,2.287)
      }
    }
  }
  if(!entries.length)return null
  const geo=new T.PlaneGeometry(1,1)
  geo.rotateX(-Math.PI/2)
  const mat=new T.ShaderMaterial({
    transparent:true,depthWrite:false,
    vertexShader:`varying vec2 local;
    void main(){
      local=uv-.5;
      gl_Position=projectionMatrix*modelViewMatrix*instanceMatrix*vec4(position,1.);
    }`,
    fragmentShader:`varying vec2 local;
    void main(){
      float occlusion=exp(-dot(local,local)*18.)*.617+exp(-dot(local,local)*65.)*.32;
      gl_FragColor=vec4(.0018,.0023,.0042,occlusion);
    }`})
  const o=new T.InstancedMesh(geo,mat,entries.length)
  o.name='GroundContact'
  for(let [i,[x,y,z,w,d,a]] of entries.entries()){
    magic.position.set(x,y,z);magic.rotation.set(0,a,0)
    magic.scale.set(w,1,d);magic.updateMatrix()
    o.setMatrixAt(i,magic.matrix)
  }
  return o
}
export function embers(u) {
  const count=1370,data=[]
  let seed=1147
  const random=()=>((seed=Math.imul(seed,16807)>>>0)/4294967296)
  for(let i=0;i<count;i++){
    const r=Math.sqrt(random())*36,ang=random()*Math.PI*2
    data.push(Math.sin(ang)*r,random()*32,Math.cos(ang)*r+7)
  }
  const geo=new T.BufferGeometry()
  geo.setAttribute('position',new T.Float32BufferAttribute(data,3))
  const mat=new T.ShaderMaterial({uniforms:u,transparent:true,depthWrite:false,blending:T.AdditiveBlending,
    vertexShader:`
      uniform vec2 resolution;
      uniform float clock;
      ${sequencing}
      varying vec3 tint;
      void main(){
        float t=clock*(.32+.18*cos(position.x*31.));
        vec3 p=position;
        p.y=mod(position.y+t,32.);
        p.x+=.91*sin(t*.79+position.y*6.1);
        p.z+=.422*sin(p.x+clock*.393);
        vec4 mv=modelViewMatrix*vec4(p,1.);
        float s=pow(.5+.5*sin(position.y*3.279+clock*1.26),2.);
        float lift=sin(p.y*.098174)*smoothstep(2.,9.,-mv.z);
        tint=mix(vec3(.56,.16,.02),vec3(1.67,.94,.51),s)*s*lift*ambience(p);
        gl_PointSize=clamp(.073*resolution.y*projectionMatrix[1][1]/max(.01,-mv.z),1.47,24.);
        gl_Position=projectionMatrix*mv;
      }`,
    fragmentShader:`varying vec3 tint;
      void main(){
        vec2 pos=(gl_PointCoord-.5)*2.;
        float r=dot(pos,pos);
        gl_FragColor=vec4(tint*(.66*exp(-r*13.)+.21*exp(-r*4.)),1.);
      }`})
  const dots=new T.Points(geo,mat)
  dots.name='WarmAir'
  dots.renderOrder=9;dots.frustumCulled=false
  return dots
}
