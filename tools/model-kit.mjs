// 从交付网格提取通用 glTF 2.0 交换件。与实时程序共用轴心、尺寸和动作方程。
import {Document,NodeIO} from '@gltf-transform/core'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js'
import * as T from 'three'
import {readFile,writeFile,mkdir} from 'node:fs/promises'
import {fileURLToPath} from 'node:url'
import {strict as assert} from 'node:assert'
import {createHash} from 'node:crypto'
import {flatten,refine} from './kit-geometry.mjs'
import {cycle} from '../src/mechanics.js'
import {bucketTip,tipOffset} from '../src/hydraulics.js'

process.chdir(fileURLToPath(new URL('../',import.meta.url)))
const out=process.argv[2]||'data/qa/validation/exchange'
await mkdir(out,{recursive:true})
const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder)
const json=async name=>JSON.parse(await readFile('public/models/'+name+'.json'))
const load=async name=>{
  const data=await readFile('public/models/'+name+'.glb')
  const {scene}=await loader.parseAsync(data.buffer.slice(data.byteOffset,data.byteOffset+data.byteLength),'')
  scene.updateMatrixWorld(true)
  return scene
}
const [source,kit,data,palette]=await Promise.all([load('song'),load('kit'),json('song'),json('palette')])
const {winch:w,jets,paper,ribbons,seated}=data.info
const io=new NodeIO()
const origin=[0,0,0],vector=a=>new T.Vector3().fromArray(a),up=new T.Vector3(0,1,0)
const pivots=new Map([['Windlass',w.axle],['BucketFork',w.hinge],['Bucket',w.bucket],['Bail',w.bucket],['CisternWater',[0,20.99,-11.1]],...paper,...ribbons,...jets.map(j=>['Palm_'+j.key,j.pivot])])
const groups=[
  ['GatesAndRoof','三门与楼阁','signs',/^(Gates|GateDepth|InnerRoofs|JadePavilion|CentralTribune|Peaks|ImmortalSilk|VotiveLantern)$/],
  ['DragonLeft','左侧草龙','dragons',/^(Head|Dragon\w*)_L$/],
  ['DragonRight','右侧草龙','dragons',/^(Head|Dragon\w*)_R$/],
  ['LionAndRider','文殊与青狮','fingers',/^(BlueLion|Manjusri|(Halo|Palm|Lotus|Basin)_L)$/],
  ['ElephantAndRider','普贤与白象','figures',/^(WhiteElephant|Samantabhadra|(Halo|Palm|Lotus|Basin)_R)$/],
  ['PaperTheatre','竿头百戏','paper',/^(Mast|Paper|SleeveWind|SideRig)_/],
  ['Hoist','山后提水','lift',/^(Skeleton|CisternWater|Windlass|HoistBearings|Bail|Bucket|BucketFork|StandingRope)$/],
  ['Lanterns','架上灯笼','colour',/^Lamp_/],
  ['Street','御街围界','paper',/^Fence_/]
]
const goals={
  Gates:33900,GateDepth:22000,InnerRoofs:31600,JadePavilion:29400,Peaks:8000,CentralTribune:9700,ImmortalSilk:3500,VotiveLantern:1750,
  Head:23400,Dragon:15600,DragonCrest:4100,DragonFrame:1830,DragonPaws:5320,
  WhiteElephant:13200,BlueLion:12600,Manjusri:17800,Samantabhadra:17800,Palm:3100,Halo:1380,Lotus:1600,Basin:1240,
  Mast:9600,Paper:1280,SleeveWind:320,Skeleton:16900,Windlass:12400,Bucket:4700,Bail:1250,BucketFork:1450,HoistBearings:2080,CisternWater:12
}
const axis=new T.Vector3(1,0,0)
const tilt=a=>new T.Quaternion().setFromAxisAngle(axis,a).toArray()
const translate=(p,v)=>p.map((e,i)=>e+v[i])
function sample(time){
  const s=cycle(time),angle=bucketTip(s.t),shift=tipOffset(angle,w)
  const bucket=[w.bucket[0],w.minHeight+(w.maxHeight-w.minHeight)*s.lift+shift.dy,w.bucket[2]+shift.dz]
  const grip=vector(bucket).add(new T.Vector3(0,w.bow,0).applyAxisAngle(axis,shift.bail))
  const top=new T.Vector3(w.axle[0],w.axle[1],w.bucket[2])
  const delta=grip.clone().sub(top)
  return {
    Bucket:{translation:bucket,rotation:tilt(angle)},
    Bail:{translation:bucket,rotation:tilt(shift.bail)},
    BucketFork:{rotation:tilt(angle)},
    Windlass:{rotation:tilt((grip.y-w.minHeight-w.bow)/w.radius)},
    CisternWater:{scale:[1,s.level,1]},
    StandingRope:{translation:top.lerp(grip,.5).toArray(),scale:[1,delta.length(),1],rotation:new T.Quaternion().setFromUnitVectors(up,delta.normalize()).toArray()}
  }
}
// 留下柜、操作台、支座及中央支架。仅选择完全落在工作区内的部件，保留木桶的全部垂直行程。
const crop={
  include:name=>!/(^paper|^kiln|flame)/i.test(name),
  keep:([x0,y0,z0,x1,y1,z1])=>x0>=-4.405&&x1<=4.405&&z0>=-17.45&&z1<=-8.8&&y0>=-.33&&
    !(y1<20&&Math.max(Math.abs(x0),Math.abs(x1))>3.62&&z0< -13.9&&z1> -14.67&&z1< -14.26)
}
const frames=Array.from({length:385},(_,k)=>sample(k/24+12))
const modelNames=[]
async function build(color){
  const id=color?'Aoshan-Hoist':'Aoshan-White'
  const doc=new Document(),scene=doc.createScene(id),buffer=doc.createBuffer()
  doc.getRoot().setDefaultScene(scene)
  const offset=color?[0,0,-w.axle[2]]:origin
  const nodeMap=new Map(),mats=new Map(),folders=new Map()
  const info={id,file:id+'.glb',unit:'m',up:'+Y',front:color?'-Z':'+Z',offset,parts:[],triangles:0,storedTriangles:0,materials:[],duration:color?16:0,groups:[],omitted:color?['水流粒子与入槽水面','灯山其余构件']:['御街与观众','龙身密集灯芯','独立高精度檐饰','喷泉、软管水面特效及火焰']}
  const attr=(type,array)=>doc.createAccessor().setType(type).setArray(array).setBuffer(buffer)
  function surface(name){
    if(!mats.has(name)){
      let [hex,metal,rough]=name==='clay'?['dedcd5',0,.83]:name==='Braid'?['c6995a',0,.74]:palette[name]||['a86e3c',0,.61]
      const mat=doc.createMaterial(name).setBaseColorFactor([...new T.Color('#'+hex).toArray(),1]).setMetallicFactor(metal).setRoughnessFactor(Math.max(.18,rough)).setDoubleSided(true)
      mats.set(name,mat)
    }
    return mats.get(name)
  }
  function createMesh(name,blocks){
    const mesh=doc.createMesh(name)
    let n=0
    for(const part of blocks){
      const {p,i,mat}=part
      n+=i.length/3
      mesh.addPrimitive(doc.createPrimitive().setIndices(attr('SCALAR',i))
        .setAttribute('POSITION',attr('VEC3',p)).setAttribute('NORMAL',attr('VEC3',part.n))
        .setMaterial(surface(mat)))
    }
    assert(n>0,name)
    info.storedTriangles+=n
    return {mesh,n}
  }
  const start=color?frames[0]:sample(.83)
  function place(name,{mesh,n},pivot=origin,custom={}){
    const group=groups.find(g=>g[3].test(name))
    assert(group,name)
    const [folder,zh,note]=group
    if(!folders.has(folder)){
      const par=doc.createNode(folder).setExtras({zh,note})
      folders.set(folder,par);scene.addChild(par)
      info.groups.push({folder,zh,note})
    }
    const props={...start[name],...custom}
    const pos=translate(props.translation||pivot,offset)
    const mark=name==='BucketFork'?'fork':name==='CisternWater'?'reservoir':name.startsWith('Palm_')?'fingers':note
    const node=doc.createNode(name).setMesh(mesh).setTranslation(pos).setExtras({note:mark,source:name,estimated:true})
    if(props.rotation)node.setRotation(props.rotation)
    if(props.scale)node.setScale(props.scale)
    folders.get(folder).addChild(node)
    nodeMap.set(name,node)
    info.parts.push({name,folder,note:mark,triangles:n,origin:pos.map(x=>+x.toFixed(5))})
    info.triangles+=n
  }
  for(const obj of source.children){
    const name=obj.name
    if(name==='BucketWater'||name.startsWith('DragonWicks'))continue
    if(color&&!groups[6][3].test(name))continue
    if(name.startsWith('Mast_')){
      const key=name.replace('Mast_','Fence_')
      const foot=[name.endsWith('L')?-12:12,0,20.33]
      const pieces=flatten(obj,foot,false,{include:()=>true,keep:b=>b[2]>-1.5})
      place(key,createMesh(key,pieces.map(b=>refine(b,2800))),foot)
    }
    const pivot=pivots.get(name)||(()=>{
      if(color)return origin
      if(name.startsWith('Mast_'))return [name.endsWith('L')?-22.9:22.9,0,15]
      const box=new T.Box3().setFromObject(obj,true),center=box.getCenter(new T.Vector3())
      return [center.x,box.min.y,center.z]
    })()
    const selection=name.startsWith('Mast_')?{include:()=>true,keep:b=>b[2]<3}:color&&name==='Skeleton'?crop:null
    const parts=flatten(obj,pivot,color,selection)
    const target=goals[name.split('_')[0]]
    assert(target,name)
    const blocks=parts.map(b=>{
      const n=b.i.length/3
      const aim=color?Math.max(Math.min(850,n),n*(name==='Windlass'?.249:name==='Skeleton'?.58:.46)):target
      return refine(b,aim,/Palm|Elephant|Lion|Manjusri|Samantabhadra|Sleeve|Paper|Head|Dragon/.test(name)?61:40,color?.009:.043)
    })
    place(name,createMesh(name,blocks),pivot)
    console.log(id,name,info.parts.at(-1).triangles)
  }
  const rope=new T.Mesh(new T.CylinderGeometry(.044,.044,1,12),new T.MeshStandardMaterial({name:'Braid'}))
  place('StandingRope',createMesh('StandingRope',flatten(rope,origin,color).map(b=>refine(b,b.i.length/3))))
  if(color){
    const clip=doc.createAnimation('Hoist-and-tip_16s')
    const time=attr('SCALAR',new Float32Array(frames.map((_,i)=>i/24)))
    for(const [name,record] of Object.entries(start)){
      for(const prop of Object.keys(record)){
        const vals=frames.flatMap(f=>prop==='translation'?translate(f[name][prop],offset):f[name][prop])
        const out=attr(prop==='rotation'?'VEC4':'VEC3',new Float32Array(vals))
        const sampler=doc.createAnimationSampler().setInput(time).setOutput(out).setInterpolation('LINEAR')
        clip.addSampler(sampler).addChannel(doc.createAnimationChannel().setSampler(sampler).setTargetPath(prop).setTargetNode(nodeMap.get(name)))
      }
    }
  }else{
    // 独立白模省去了两侧的御街楼廊，另设可移除的细杆接住从长竿伸出的灯绳和绸带。
    for(const sign of [-1,1]){
      const aux=new T.Group(),x=sign*22.9
      const startPoints=[]
      for(let j=0;j<6;j++){
        const a=new T.Vector3(x,19.036+j*1.911,15)
        const b=new T.Vector3(x+sign*(5.44+j*.361),9.339+j*1.21,11.174)
        startPoints.push(b)
        const path=new T.CatmullRomCurve3(Array.from({length:13},(_,k)=>{
          const t=k/12
          const p=a.clone().lerp(b,t)
          p.y-=4*(j%2?1.103:.966)*t*(1-t)
          return p
        }))
        aux.add(new T.Mesh(new T.TubeGeometry(path,16,.028,5,false)))
      }
      const rod=(a,b,r)=>{
        const mesh=new T.Mesh(new T.CylinderGeometry(r,r,b.distanceTo(a),10))
        mesh.quaternion.setFromUnitVectors(up,b.clone().sub(a).normalize())
        mesh.position.copy(a).lerp(b,.5)
        aux.add(mesh)
      }
      for(const i of [0,5]){
        const b=startPoints[i];rod(new T.Vector3(b.x,0,b.z),b,.107)
        rod(new T.Vector3(b.x,0,b.z),new T.Vector3(b.x,.44,b.z),.245)
      }
      rod(startPoints[0],startPoints[5],.112)
      aux.updateMatrixWorld(true)
      const name=sign<0?'SideRig_L':'SideRig_R',pt=[startPoints[0].x,0,startPoints[0].z]
      place(name,createMesh(name,flatten(aux,pt).map(b=>refine(b,b.i.length/3))),pt)
    }
  }
  {
    const lamps=new Map()
    for(const [k,[x,y,z,r,style]] of data.lamps.entries()){
      if(color&&!(Math.abs(x)<4.3&&z< -12.95&&(Math.abs(Math.abs(x)-3.858)<.01||Math.abs(Math.abs(x)-3.15)<.01||Math.abs(Math.abs(x)-3.615)<.01)))continue
      const key=(seated.includes(k)?'Seat_':'Lantern_')+style+(color?'_0_1':'_0_0')
      if(!lamps.has(key)){
        const blocks=flatten(kit.getObjectByName(key),origin,color).map(b=>color?refine(b,b.i.length/3):refine(b,92,55,.081))
        lamps.set(key,createMesh(key,blocks))
      }
      place('Lamp_'+String(k).padStart(3,'0'),lamps.get(key),[x,y,z],{rotation:new T.Quaternion().setFromAxisAngle(up,x*.132).toArray(),scale:[r,r,r]})
    }
  }
  info.materials=[...mats.keys()]
  info.added=color?[]:['SideRig_L','SideRig_R']
  const binary=await io.writeBinary(doc)
  info.bytes=binary.length;info.sha256=createHash('sha256').update(binary).digest('hex')
  console.log(id,info.triangles,info.storedTriangles,info.bytes,info.materials)
  await writeFile(out+'/'+info.file,binary)
  modelNames.push(info)
}
await build(true)
await build(false)
await writeFile(out+'/parts.json',JSON.stringify({scene:'汴京鳌山',models:modelNames},null,2)+'\n')
