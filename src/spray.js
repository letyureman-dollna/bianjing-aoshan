import * as T from 'three'
const {PI,sin,cos,sqrt,min,max,hypot}=Math
const g=9.81
const rand=i=>{const n=sin(i*71.412+69.243)*6713.577;return n-Math.floor(n)}

// 每颗水滴在世界坐标中有自己的轨迹。用球面法线计算天光、边缘和小面积灯影。
function drops(geom,u,count,veil=false){
  const parcel=new T.BufferAttribute(new Float32Array(count*3),3).setUsage(T.DynamicDrawUsage)
  for(let i=0;i<count;i++){
    const v=rand(i*7.81)
    parcel.setXYZ(i,(veil?.0031:.0046)+(veil?.0088:.0164)*v*v,.26+rand(i*.813)*.71,1)
  }
  geom.setAttribute('drop',parcel)
  const material=new T.ShaderMaterial({
    uniforms:{resolution:u.resolution,power:u.power,clock:u.clock},
    transparent:true,depthWrite:false,blending:T.AdditiveBlending,
    vertexShader:`
      attribute vec3 drop;
      uniform vec2 resolution;
      uniform float clock;
      varying vec2 sparkle;
      varying vec3 lamp;
      void main(){
        vec4 p=modelViewMatrix*vec4(position,1.);
        float size=drop.x*resolution.y*projectionMatrix[1][1]/max(.082,-p.z);
        gl_Position=projectionMatrix*p;
        gl_PointSize=clamp(size+1.07,1.64,40.);
        vec3 key=vec3((position.x>0.?1.:-1.)*8.46,7.29,13.17);
        lamp=normalize(mat3(viewMatrix)*(key-position));
        float energy=smoothstep(.013,1.78,size);
        sparkle=vec2(drop.z*(.18+.82*energy)*(.58+.71*drop.y),drop.y);
        if(drop.z<.002||p.z>-.06)gl_Position=vec4(2.,2.,2.,1.);
      }`,
    fragmentShader:`
      varying vec2 sparkle;
      varying vec3 lamp;
      uniform float power;
      void main(){
        vec2 st=vec2(gl_PointCoord.x,1.-gl_PointCoord.y)*2.-1.;
        float r2=dot(st,st);
        if(r2>=1.)discard;
        vec3 normal=vec3(st,sqrt(max(0.,1.-r2)));
        vec3 dir=reflect(vec3(0.,0.,-1.),normal);
        float edge=pow(1.-normal.z,1.26);
        float sky=smoothstep(-.17,.85,dir.y);
        float sun=pow(max(.0,dot(dir,normalize(vec3(-.61,.77,.34)))),11.);
        float spec=pow(max(.0,dot(dir,normalize(lamp))),8.);
        float spark=pow(max(0.,dot(normal,normalize(vec3(.31,.35,.86)))),17.);
        vec3 light=vec3(.127,.346,.483)*(.37+.84*sky+edge);
        light+=vec3(.87,1.37,1.78)*(sun+spark*.48+edge*.77);
        light+=vec3(2.49,1.26,.35)*(spec+.34*sparkle.y*edge)*power;
        gl_FragColor=vec4(light,(1.-smoothstep(.59,1.,r2))*sparkle.x);
      }`
  })
  const points=new T.Points(geom,material)
  points.frustumCulled=false;points.renderOrder=veil?7:6
  return points
}
export function mist(geo,u){return drops(geo,u,geo.attributes.position.count,true)}

// 取过去半秒的五处撞水点。弹起后的水滴保持出生位置和初速度，不会整群随手掌横移。
export function splash(group,u,pool,impact){
  const N=172,count=5*N
  const geo=new T.BufferGeometry()
  const pos=new T.BufferAttribute(new Float32Array(3*count),3).setUsage(T.DynamicDrawUsage)
  geo.setAttribute('position',pos)
  const cloud=drops(geo,u,count),opacity=geo.attributes.drop
  cloud.name='碎玉'
  group.add(cloud)
  const parcels=Array.from({length:count},(_,i)=>{
    const angle=PI*2*rand(i+112.446),reach=.058+.56*rand(2*i+3.45)
    const h=.019+.316*rand(i+18.971)**2
    const duration=sqrt(8*h/g)
    return {off:rand(i+.657),duration,vx:reach*cos(angle)/duration,vz:reach*sin(angle)/duration}
  })
  const trail=Array.from({length:13},()=>new T.Vector3())
  function update(t){
    let live=0
    for(let j=0;j<5;j++){
      for(let k=0;k<13;k++)impact(j,t-.047*k,trail[k])
      for(let k=0;k<N;k++){
        const i=j*N+k,{off,duration,vx,vz}=parcels[i]
        const phase=off+t/duration
        const age=(phase-Math.floor(phase))*duration
        const a=age/.047,b=a|0,f=a-b
        const l=trail[b],r=trail[b+1]
        let x=l.x+(r.x-l.x)*f+vx*age-pool.x,z=l.z+(r.z-l.z)*f+vz*age-pool.z
        const water=l.y+(r.y-l.y)*f
        const y=g*.5*(duration-age)*age
        const dist=hypot(x,z)
        const fade=min(1,age*86,(duration-age)*83,max(0,(1.788-dist)*8))
        const v=water*fade
        if(v>.002)live++
        opacity.setZ(i,v)
        pos.setXYZ(i,pool.x+x,pool.y+.006+y,pool.z+z)
      }
    }
    pos.needsUpdate=opacity.needsUpdate=true;cloud.visible=!!live
  }
  return {cloud,update,parcels}
}
