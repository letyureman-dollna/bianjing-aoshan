import {splash,mist} from './spray.js'
import * as T from 'three'
import {vector} from './data.js'
import {bucketTip,bucketSpill,waterBudget} from './hydraulics.js'
const {PI,sin,cos,sqrt,abs,max,min}=Math
const clamp=(x,a=0,b=1)=>max(a,min(b,x))
const ease=(a,b,t)=>T.MathUtils.smoothstep(t,a,b)
const UP=new T.Vector3(0,1,0)
const g=9.81

// 水位与辘轳行程用同一时钟，出水示意值不代表历史实测流量。
export function cycle(seconds){
  const t=((seconds+4)%16+16)%16
  const lift=ease(.15,5.84,t)-ease(7.606,13.91,t)
  const pour=bucketTip(t)/1.771
  // 平滑阀门开度的积分，关阀后柜内水位保持不变。
  const integrated=(a,b)=>{
    const u=clamp((t-a)/(b-a))
    return (b-a)*u*u*u*(1-.5*u)+max(0,t-b)
  }
  const out=t-integrated(9.1,9.55)+integrated(13.07,13.66)
  const level=clamp(.875+waterBudget.stroke*(ease(7.126,7.977,t)-out/waterBudget.valveSeconds))
  const bucketFill=clamp(1-ease(6.186,6.786,t)+ease(13.705,14.046,t))
  const valve=1-ease(9.1,9.55,t)+ease(13.07,13.66,t)
  return {t,lift,pour,level,valve,bucketFill}
}
function rotation(time,s){
  return new T.Quaternion().setFromEuler(new T.Euler(-.138*Math.sin(time*1.45+s*.45)-.025,.143*Math.sin(time*.96+s),.089*s*Math.cos(time*.84),'YXZ'))
}
const tubeIndices=(steps,n)=>{
  const values=[]
  for(let i=0;i<steps;i++)for(let j=0;j<n;j++){
    let a=i*n+j,b=i*n+(j+1)%n
    values.push(a,b,a+n,b,b+n,a+n)
  }
  return values
}
function jetSystem(group,reg,jet,u){
  const pivot=vector(jet.pivot),s=jet.side
  const start=jet.tips.map(v=>vector(v).sub(pivot))
  const pool=vector(jet.pool);pool.y=.321
  const nozzle=reg['Palm_'+jet.key]
  const steps=49,around=6
  const streams=[]
  const material=new T.ShaderMaterial({
    uniforms:{...u,transmit:{value:0},pixelStep:{value:new T.Vector2()},liquidBackdrop:{value:null}},transparent:true,depthWrite:false,side:T.DoubleSide,
    vertexShader:`
      attribute float strength;
      varying float force;
      varying vec3 wn,view,world;
      varying vec2 st;
      void main(){
        force=strength;st=uv;world=position;
        wn=normalMatrix*normal;
        vec4 p=modelViewMatrix*vec4(position,1.);
        view=-p.xyz;
        gl_Position=projectionMatrix*p;
      }
    `,
    fragmentShader:`
      varying float force;
      varying vec3 wn,view,world;
      varying vec2 st;
      uniform float clock,transmit,power;
      uniform vec2 pixelStep;
      uniform sampler2D liquidBackdrop;
      void main(){
        if(force<.025)discard;
        vec3 N=normalize(wn);
        vec3 V=normalize(view);
        float fres=pow(1.-abs(dot(N,V)),2.);
        float wave=sin((st.y-clock*.967)*118.+st.x*24.)*.45+.52;
        float glitter=pow(.5+.5*sin(st.y*88.-69.*clock+sin(st.y*72.)),8.);
        vec3 reflection=vec3(1.,.58,.26)*pow(max(.0,dot(reflect(-V,N),normalize(vec3(-.4,.63,.53)))),9.);
        vec3 c=vec3(.094,.437,.59)+fres*vec3(.77,1.23,1.59)+reflection*2.53+glitter*vec3(.63,.81,.95);
        float alpha=(.46+.15*wave+.41*fres)*force;
        if(transmit>.5){
          // 射流相当于一根方向变化的水柱。沿局部法线偏折后面灯市的光，混入两处灯位的反光。
          vec2 phase=vec2(st.y-clock*.76,st.y-clock*.72);
          vec2 slope=vec2(sin(phase.x*182.+sin(st.y*96.)),cos(phase.y*167.+world.x*14.71));
          vec3 n=normalize(N+vec3(slope*.124,glitter*.087));
          vec3 R=reflect(-V,n);
          float edge=pow(1.-min(1.,abs(dot(V,n))),3.6);
          float f=.023+.977*edge;
          vec2 shift=n.xy+vec2(.21*slope.y,.16*slope.x);
          vec2 loc=clamp(gl_FragCoord.xy*pixelStep+vec2(pixelStep.x/pixelStep.y,1.)*shift*(.0058+.043/max(1.,length(view))),.001,.999);
          vec3 src=texture2D(liquidBackdrop,loc).rgb;
          vec3 background=min(src,vec3(5.5))*vec3(.58,.78,.91);
          float side=world.x>0.?1.:-1.;
          vec3 light=normalize(mat3(viewMatrix)*(vec3(side*8.46,7.29,13.17)-world));
          vec3 bottom=normalize(mat3(viewMatrix)*(vec3(side*5.5,1.36,15.12)-world));
          float amber=pow(max(0.,dot(R,light)),8.);
          float cool=pow(max(0.,dot(R,bottom)),8.);
          c=mix(background,vec3(.38,.73,.92),.29+.53*f);
          c+=vec3(.63,1.073,1.33)*(.16+.5*glitter+.21*edge+.1*wave);
          c+=vec3(3.75,1.72,.47)*amber*power+vec3(.24,.93,1.73)*cool;
          c+=reflection*(.31+.46*wave)*power;
          alpha=force*(.48+.17*wave+.26*f);
        }
        gl_FragColor=vec4(c,alpha);
      }
    `})
  for(let j=0;j<5;j++){
    const geo=new T.BufferGeometry(),num=(steps+1)*around
    for(let [key,n] of [['position',3],['normal',3],['strength',1],['uv',2]]){
      const q=new T.BufferAttribute(new Float32Array(num*n),n).setUsage(T.DynamicDrawUsage)
      geo.setAttribute(key,q)
    }
    geo.setIndex(tubeIndices(steps,around))
    const m=new T.Mesh(geo,material);m.frustumCulled=false;m.renderOrder=4;group.add(m)
    streams.push({mesh:m,position:geo.attributes.position,normal:geo.attributes.normal,strength:geo.attributes.strength,uv:geo.attributes.uv})
  }
  const rings=[]
  const circle=new T.RingGeometry(.954,1,40)
  for(let j=0;j<14;j++){
    const m=new T.Mesh(circle,new T.MeshBasicMaterial({color:0xaeebff,transparent:true,opacity:.49,depthWrite:false,blending:T.AdditiveBlending,side:T.DoubleSide}))
    m.rotation.x=-PI/2;m.renderOrder=4;group.add(m);rings.push(m)
  }
  const origin=new T.Vector3(),target=new T.Vector3(),p=new T.Vector3(),tmp=new T.Vector3()
  const tangent=new T.Vector3(),normal=new T.Vector3(),binormal=new T.Vector3()
  const hit=[0,1,2,3,4].map(()=>new T.Vector3())
  const veilGeo=new T.BufferGeometry(),countPerJet=53
  const veilXYZ=new T.BufferAttribute(new Float32Array(5*countPerJet*3),3).setUsage(T.DynamicDrawUsage)
  veilGeo.setAttribute('position',veilXYZ)
  const veil=mist(veilGeo,u)
  group.add(veil)
  const q=new T.Quaternion(),euler=new T.Euler(0,0,0,'YXZ')
  const qAt=t=>q.setFromEuler(euler.set(-.138*sin(t*1.45+s*.45)-.025,.143*sin(t*.96+s),.089*s*cos(t*.84),'YXZ'))
  const parcel=Array.from({length:steps+1},()=>new T.Vector3())
  const aperture=new Float64Array(steps+1)
  const residual=[0,0,0,0,0]
  const previous=new T.Vector3()
  function impact(j,when,out){
    let flight=1.294,emitted
    for(let i=0;i<3;i++){
      emitted=when-flight
      previous.copy(start[j]).applyQuaternion(qAt(emitted)).add(pivot)
      const vy=1.568+.173*cos(j*1.61+emitted*.87)
      flight=(vy+sqrt(vy*vy+2*g*(previous.y-pool.y)))/g
    }
    const {valve,level}=cycle(emitted),p=.94+.06*level,spread=(j-2)*.345
    const x=pool.x+spread+.431*sin(emitted*.96+s)
    const z=pool.z-.28*cos(emitted+j*1.45)-s*spread*.34
    out.set(previous.x+(x-previous.x)*p,valve,previous.z+(z-previous.z)*p)
  }
  const spray=splash(group,u,pool,impact)
  function update(t){
    nozzle.quaternion.copy(rotation(t,s))
    const flags=cycle(t)
    let tail=0
    // 用出水时的掌心姿态和喷口计算每个水团的抛物线，水流落池需要时间。
    for(let j=0;j<5;j++){
      const {mesh,position,normal:n,strength,uv}=streams[j]
      let count=0
      for(let k=0;k<=steps;k++){
        const b=k/steps
        let flight=1.294,vy,emitted
        for(let n=0;n<3;n++){
          emitted=t-flight*b
          origin.copy(start[j]).applyQuaternion(qAt(emitted)).add(pivot)
          vy=1.568+.173*cos(j*1.61+emitted*.87)
          flight=(vy+sqrt(vy*vy+2*g*(origin.y-pool.y)))/g
        }
        const {valve,level}=cycle(emitted)
        const pressure=.94+(.06*level)
        const elapsed=b*flight
        const spread=(j-2)*.345
        target.copy(pool)
        target.x+=spread+.431*sin(emitted*.96+s)
        target.z-=.28*cos(emitted+j*1.45)+s*spread*.34
        p.lerpVectors(origin,target,pressure*b)
        p.y=origin.y+vy*elapsed-.5*g*elapsed*elapsed
        parcel[k].copy(p);aperture[k]=valve
        tangent.subVectors(target,origin).multiplyScalar(pressure/flight)
        tangent.y=vy-g*elapsed
        const speed=tangent.length()
        const ripple=sin(b*32.-t*33.+j)*sin(b*15.-t*21.)*b
        const radius=sqrt(waterBudget.oneFlow*valve/(PI*speed))*(1.+ripple*.214)
        tangent.normalize()
        normal.crossVectors(tangent,UP).normalize();binormal.crossVectors(tangent,normal).normalize()
        for(let a=0;a<around;a++){
          const angle=2*PI*a/around
          tmp.copy(normal).multiplyScalar(cos(angle)).addScaledVector(binormal,sin(angle))
          const i=k*around+a
          n.setXYZ(i,tmp.x,tmp.y,tmp.z)
          position.setXYZ(i,p.x+tmp.x*radius,p.y+tmp.y*radius,p.z+tmp.z*radius)
          strength.setX(i,valve);uv.setXY(i,a/around,b)
        }
        if(k===steps){hit[j].copy(p);residual[j]=valve;tail+=valve/5}
        count+=valve
      }
      mesh.visible=count>.01
      for(let arr of [position,n,strength,uv])arr.needsUpdate=true
      for(let k=0;k<countPerJet;k++){
        const b=((k*.61803+t*(.72+.038*cos(k)))%1+1)%1
        const u=b*steps,m=Math.min(steps-1,Math.floor(u)),n=j*countPerJet+k
        if(aperture[m]<.085){veilXYZ.setXYZ(n,0,-2048,0);continue}
        tmp.lerpVectors(parcel[m],parcel[m+1],u-m)
        const r=(.012+.079*b)*sin(PI*b)**.51
        veilXYZ.setXYZ(n,tmp.x+r*cos(2.14*k),tmp.y+r*sin(5.15*k),tmp.z+r*sin(.87*k))
      }
    }
    veilXYZ.needsUpdate=true
    spray.update(t)
    rings.forEach((m,i)=>{
      const b=((t*1.076+.137*i)%1+1)%1
      m.visible=tail>.01
      m.position.copy(hit[i%5]);m.position.y=.327+.0004*i
      m.material.opacity=(1-b)*.176*tail
      m.scale.setScalar(.091+b*.536)
    })
    return flags
  }
  return {update,hit,pool,streams,residual,spray,impact,name:jet.key}
}
function rope(group){
  // 在提梁端固定绳纹。长度变化时，绞距仍以场景单位计。
  const body=new T.CylinderGeometry(.044,.044,1,21,1080,true)
  const shape=body.attributes.position
  const mat=new T.MeshStandardMaterial({color:0xc6995a,roughness:.746})
  for(let i=0;i<shape.count;i++){
    const a=Math.atan2(shape.getZ(i),shape.getX(i))
    const scale=1+.111*cos(3*a)
    shape.setXYZ(i,shape.getX(i)*scale,shape.getY(i),shape.getZ(i)*scale)
  }
  const deployed={value:1}
  mat.onBeforeCompile=sh=>{
    sh.uniforms.deployed=deployed
    sh.vertexShader='uniform float deployed;\n'+sh.vertexShader
      .replace('#include <beginnormal_vertex>',`
        #include <beginnormal_vertex>
        float relative=position.y-.5;
        float angle=relative*deployed*25.97;
        mat2 braid=mat2(cos(angle),sin(angle),-sin(angle),cos(angle));
        float phi=atan(position.z,position.x);
        float slope=.333*sin(3.*phi)/(1.+.111*cos(3.*phi));
        vec2 radial=normalize(position.xz);
        vec2 flank=vec2(-radial.y,radial.x);
        objectNormal.xz=braid*(radial+slope*flank);
        objectNormal.y=-slope*length(position.xz)*deployed*25.97;
      `)
      .replace('#include <begin_vertex>',`
        #include <begin_vertex>
        transformed.xz=braid*position.xz;
      `)
  }
  const line=new T.Mesh(body,mat)
  line.name='StandingRope'
  group.add(line)
  return (p,q)=>{
    const delta=new T.Vector3().subVectors(q,p)
    line.position.lerpVectors(p,q,.5)
    deployed.value=line.scale.y=delta.length()
    line.quaternion.setFromUnitVectors(UP,delta.normalize())
  }
}
export function waterTheatre(model,u){
  const {registry:r,group,info}=model
  const {bucket,axle,maxHeight,minHeight,bow,radius}=info.winch
  const jets=info.jets.map(j=>jetSystem(group,r,j,u))
  const ropeSet=rope(group),top=vector(axle)
  top.z=bucket[2]
  const beads=[],routes=[]
  info.pipes.forEach(pipe=>{
    const path=new T.CatmullRomCurve3(pipe.map(vector))
    for(const [rad,alpha,color] of [[.108,.72,0x1eb9dc],[.223,.22,0x1daadd],[.414,.065,0x83e6ff]]){
      const mesh=new T.Mesh(new T.TubeGeometry(path,84,rad,9,false),new T.MeshBasicMaterial({color,transparent:true,opacity:alpha,depthTest:false,depthWrite:false,blending:T.AdditiveBlending}))
      mesh.renderOrder=13;group.add(mesh);routes.push(mesh)
    }
    const g=new T.SphereGeometry(.119,7,5),m=new T.MeshBasicMaterial({color:0xa7faff,depthTest:false,depthWrite:false,transparent:true,opacity:.94})
    for(let i=0;i<24;i++){
      const b=new T.Mesh(g,m);b.renderOrder=15;group.add(b);beads.push({b,i,path})
    }
  })
  // 纸人以提线为轴。两组正交的行波仅改变飘带曲率，靠近肩头的控制点始终不动。
  const acrobats=info.paper.map(([name,point],i)=>{
    const joint=r[name],veilName=info.ribbons?.[i]?.[0],veil=r[veilName],curves=[]
    if(veil){
      veil.userData.wave=[0,0]
      veil.traverse(o=>{
        if(o.isMesh&&o.morphTargetInfluences?.length===2)curves.push(o.morphTargetInfluences)
      })
    }
    return {joint,veil,curves,x:point[0],z:point[1]}
  })
  const pour=bucketSpill(group,info,u)
  r.BucketWater.visible=false
  const update=(t,inspect=false)=>{
    const state=cycle(t)
    acrobats.forEach(({joint,veil,curves,x,z},i)=>{
      const phase=t*PI/8
      const gust=phase*3+x*.173+z*.105
      const amplitude=.79+.21*sin(phase*2+i*.334)
      const wave=phase*6+i*1.087+.373*sin(gust)
      const roll=(z>34?.103:z>29?.152:.189)*sin(gust)+.047*cos(5*phase+i*1.58)
      joint.rotation.set(.127*cos(gust+i*.283),.436*sin(2*phase+i*.277)+.096*cos(gust),roll)
      if(veil){
        veil.quaternion.copy(joint.quaternion)
        const a=amplitude*cos(wave),b=-amplitude*sin(wave)
        veil.userData.wave[0]=a;veil.userData.wave[1]=b
        for(const curve of curves){curve[0]=a;curve[1]=b}
      }
    })
    r.CisternWater.scale.y=state.level
    r.Bucket.position.y=minHeight+(maxHeight-minHeight)*state.lift
    const pouring=pour.update(state,r.Bucket)
    r.BucketFork.rotation.x=pouring.tilt
    r.Bail.position.copy(r.Bucket.position)
    r.Bail.rotation.x=pouring.shift.bail
    const handle=new T.Vector3(0,bow,0).applyQuaternion(r.Bail.quaternion).add(r.Bail.position)
    r.Windlass.rotation.x=(handle.y-minHeight-bow)/radius
    ropeSet(top,handle)
    routes.forEach(o=>o.visible=inspect)
    beads.forEach(({b,i,path})=>{
      b.visible=inspect&&state.valve>.03
      if(b.visible)path.getPointAt(((i/24+t*.23)%1+1)%1,b.position)
    })
    for(let j of jets){
      j.update(t)
      j.hit.forEach((p,k)=>u.basinContacts.value[k+(j.name==='R'?5:0)].set(p.x,p.z,j.residual[k]))
    }
    return {...state,pouring}
  }
  return {update,jets,wet:pour.parts}
}
