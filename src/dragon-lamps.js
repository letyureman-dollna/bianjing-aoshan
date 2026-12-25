import * as T from 'three'
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js'
import {sequencing} from './illumination.js'
import profiles from '../art/cinema/lightcups.json' with {type:'json'}

// 远处沿用灯阵光点。靠近时，共享一副有口沿、油面和火舌的旋压灯盏。
function turned(profile,tag,steps){
  const part=new T.LatheGeometry(profile.map(([h,r])=>new T.Vector2(r,h)),steps)
  part.setAttribute('craft',new T.Float32BufferAttribute(new Float32Array(part.attributes.position.count).fill(tag),1))
  return part
}
const key=Symbol('lampGeometry')
function lamp(){
  if(lamp[key])return lamp[key]
  const parts=[
    turned([[-.53,1.037],[-.491,1.096],[-.396,1.103],[-.335,1.057],[-.329,.999],[-.348,.931],[-.52,.837]],0,18),
    turned([[-.438,.897],[-.442,.238],[-.47,0]],1,14),
    turned([[-.478,.149],[-.286,.122],[-.226,0]],2,9),
    turned([[-.386,.112],[-.283,.426],[.018,.628],[.395,.549],[.928,.322],[1.364,.155],[1.72,.049],[1.927,.001]],3,12)
  ]
  const geometry=mergeGeometries(parts)
  parts.forEach(g=>g.dispose())
  lamp[key]=geometry
  return geometry
}
export function detailLamps(group,points,palette,u,mode='dragon',members=null,city=false){
  const dragon=mode==='dragon'
  const rows=new Map()
  const sample=members?members.map(i=>points[i]):points
  for(const [x,y,z,r,c,t,part] of sample){
    if(dragon&&part!==1&&part!==2)continue
    const index=dragon?part*80+Math.floor(t*72):Math.floor(x/7)+Math.floor(y/7)*128+Math.floor(z/7)*4096
    if(!rows.has(index))rows.set(index,{lights:[],box:new T.Box3(),size:0})
    const row=rows.get(index)
    const center=new T.Vector3(x,y,z)
    row.box.expandByPoint(center)
    row.lights.push({center,r,t,c:palette[c]})
    row.size=Math.max(row.size,r)
  }
  if(!rows.size)return null
  for(const row of rows.values())row.box.expandByScalar(row.size*2.5)
  const geometry=dragon?lamp().clone():turned(profiles.tongue,3,28)
  const max=sample.length
  const energy=new T.InstancedBufferAttribute(new Float32Array(4*max),4).setUsage(T.DynamicDrawUsage)
  geometry.setAttribute('fuel',energy)
  const mat=new T.ShaderMaterial({
    uniforms:u,
    vertexShader:`
      ${sequencing}
      uniform float clock;
      uniform vec2 resolution;
      attribute vec4 fuel;
      attribute float craft;
      varying vec3 fire;
      varying vec3 normalEye;
      varying vec3 lookEye;
      varying float layer,level,lit;
      void main(){
        vec3 origin=instanceMatrix[3].xyz;
        vec4 eye=modelViewMatrix*vec4(origin,1.);
        float size=instanceMatrix[0].x;
        float px=size*resolution.y*projectionMatrix[1][1]/max(1.,-eye.z);
        float fade=smoothstep(4.25,9.,px)*(1.-smoothstep(13.,18.,-eye.z));
        float wind=dot(origin,vec3(56.31,-31.22,8.287));
        float flicker=.91+.155*sin(wind+3.143*clock);
        float pulse=${dragon?'.62+.46*pow(.5+.5*cos(13.*fuel.w-1.522*clock),3.)':'.798+.082*cos(5.2*clock+wind)'};
        float sweep=${dragon?'kindle(.141+.855*fuel.w,.025)':city?'.721':'kindle(lampOrder(origin),.025)'};
        lit=power*sweep*fade;
        vec3 p=position;
        layer=craft;
        level=p.y;
        if(craft>2.5){
          float fuelHeight=.974+.153*sin(wind*.361)+.081*cos(wind*1.63);
          p.y=(.386+p.y)*fuelHeight*(.811+.188*flicker+.094*cos(6.*clock+wind))-.386;
          p.xz*=.962+.117*cos(wind*.713+clock*1.51);
          float reach=pow(max(0.,p.y),1.49);
          p.x+=reach*(.122+.082*sin(wind+2.385*clock));
          p.z+=reach*(.054*cos(.681*wind+3.56*clock));
          p=vec3(0.,-.422,0.)+(p-vec3(0.,-.422,0.))*clamp(lit*1.9,0.,1.);
        }
        fire=fuel.rgb*pulse*flicker;
        vec4 mv=modelViewMatrix*instanceMatrix*vec4(p,1.);
        normalEye=normalMatrix*normal;
        lookEye=-mv.xyz;
        gl_Position=projectionMatrix*mv;
      }
    `,
    fragmentShader:`
      varying vec3 fire;
      varying vec3 normalEye;
      varying vec3 lookEye;
      varying float layer,level,lit;
      void main(){
        vec3 N=normalize(normalEye);
        vec3 V=normalize(lookEye);
        float facing=max(.0,dot(N,V));
        float rim=pow(1.-facing,2.);
        vec3 color;
        if(layer>2.5){
          float core=pow(facing,1.42)*(1.-smoothstep(-.12,1.41,level));
          float hot=smoothstep(-.38,-.077,level)*(1.-smoothstep(.417,1.975,level));
          float root=1.-smoothstep(-.366,.0,level);
          vec3 wick=vec3(.244,.136,.213)+fire*.24;
          color=mix(fire*(1.191+hot*2.235)+vec3(2.79,1.967,.801)*core,wick,root)*lit;
          ${dragon?'':`
          float neck=smoothstep(.39,1.375,level);
          float heart=pow(facing,1.64)*(1.-smoothstep(.17,1.22,level));
          float base=1.-smoothstep(-.348,.093,level);
          vec3 transparentEdge=fire*mix(vec3(1.95,1.47,.89),vec3(.867,.497,.244),neck);
          vec3 brightWick=fire*vec3(3.412,3.93,4.08)+vec3(1.647,1.309,.61)*heart;
          vec3 outer=mix(transparentEdge,brightWick,heart);
          color=lit*mix(outer,vec3(.224,.115,.205)+fire*.149,base);
          `}
        }else if(layer>1.5){
          color=vec3(.071,.018,.01)+fire*lit*.57;
        }else if(layer>.5){
          color=vec3(.063,.022,.015)+fire*lit*(.21+.53*rim);
        }else{
          float glint=pow(max(0.,dot(N,normalize(vec3(.387,.631,.753)+V))),16.);
          color=vec3(.267,.121,.033)*(.22+lit)+fire*lit*(.331+.416*rim)+vec3(2.98,1.474,.349)*glint*(.18+lit);
        }
        gl_FragColor=vec4(color,1.);
      }
    `
  })
  const draw=new T.InstancedMesh(geometry,mat,max)
  draw.name=dragon?'DragonOilFlames':'EaveOilFlames'
  draw.count=0;draw.frustumCulled=false
  draw.instanceMatrix.setUsage(T.DynamicDrawUsage)
  group.add(draw)
  const frustum=new T.Frustum(),proj=new T.Matrix4(),matrix=new T.Matrix4()
  const previous=new T.Matrix4(),p=new T.Vector3()
  let lastHeight=-1
  return camera=>{
    if(!draw.visible)return
    const inv=camera.matrixWorldInverse
    const projection=camera.projectionMatrix
    const height=u.resolution.value.y,f=projection.elements[5]
    proj.multiplyMatrices(projection,inv)
    if(previous.equals(proj)&&height===lastHeight)return
    previous.copy(proj);lastHeight=height
    frustum.setFromProjectionMatrix(proj)
    const aspect=camera.aspect
    let i=0
    for(const {box,lights} of rows.values()){
      if(box.distanceToPoint(camera.position)>18.6||!frustum.intersectsBox(box))continue
      for(const {center,r,c,t} of lights){
        p.copy(center).applyMatrix4(inv)
        const z=-p.z,span=Math.max(0,z)/f
        if(z>18||z<-.4||r*f*height<4.25*Math.max(z,1)||Math.abs(p.x)>span*aspect+r*2.5||Math.abs(p.y)>span+r*2.5)continue
        matrix.makeScale(r,r,r).setPosition(center)
        draw.setMatrixAt(i,matrix)
        energy.setXYZW(i,c.r,c.g,c.b,t)
        i++
      }
    }
    draw.count=i
    if(!i)return
    for(const a of [draw.instanceMatrix,energy]){
      a.clearUpdateRanges()
      a.addUpdateRange(0,a.itemSize*i)
      a.needsUpdate=true
    }
  }
}
