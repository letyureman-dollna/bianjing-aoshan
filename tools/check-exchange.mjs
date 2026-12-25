// 以另一个运行环境重新载入交换件，逐帧和原交互模型的关节、绳端对照。
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {readFile,writeFile,mkdir} from 'node:fs/promises'
import * as T from 'three'
import {strict as assert} from 'node:assert'
import {createHash} from 'node:crypto'
import {waterTheatre} from '../src/mechanics.js'
import {common} from '../src/data.js'
import records from '../content/research/汴京鳌山考据.json' with {type:'json'}

const path=process.argv[2]||'delivery/模型'
const json=async file=>JSON.parse(await readFile(file))
const doc=await json(path+'/parts.json')
const full=await json('public/models/song.json').catch(()=>null)
const summary={scene:doc.scene,checkedAgainstFull:!!full,files:{}}
const loader=new GLTFLoader()
for(const meta of doc.models){
  const file=meta.file
  const bytes=await readFile(path+'/'+file)
  assert.equal(bytes.length,meta.bytes)
  assert.equal(createHash('sha256').update(bytes).digest('hex'),meta.sha256)
  const gltf=await loader.parseAsync(bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength),'')
  const {scene,animations,parser}=gltf
  assert(!parser.json.extensionsRequired&&!parser.json.images)
  const get=s=>scene.getObjectByName(s)
  assert.equal(meta.groups.length,scene.children.length)
  assert.equal(meta.parts.length,new Set(meta.parts.map(p=>p.name)).size)
  let triangles=0
  for(const p of meta.parts){
    const node=get(p.name)
    assert(node&&node.parent.name===p.folder,p.name)
    assert(records.notes.some(n=>n.id===p.note))
    assert(node.position.distanceTo(new T.Vector3(...p.origin))<.00002)
    const before=triangles
    node.traverse(o=>{
      if(o.isMesh){
        triangles+=o.geometry.index.count/3
        assert(o.geometry.getAttribute('normal'))
        assert(!o.material.map)
      }
    })
    assert.equal(triangles-before,p.triangles,p.name)
  }
  assert.equal(triangles,meta.triangles)
  const detail=summary.files[file]={sha256:meta.sha256,objects:meta.parts.length,groups:meta.groups.length,triangles}
  if(!meta.duration){
    assert.equal(animations.length,0)
    assert.equal(meta.materials.length,1)
    assert.equal(meta.groups.length,9)
    assert.equal(meta.parts.filter(p=>p.name.startsWith('Paper_')).length,16)
    assert.equal(meta.parts.filter(p=>p.name.startsWith('Lamp_')).length,748)
    for(const id of ['Mast_L','Mast_R','SideRig_L','SideRig_R','Fence_L','Fence_R','Manjusri','Samantabhadra','Head_R','Head_L'])assert(get(id))
  }else{
    assert.equal(animations.length,1)
    const clip=animations[0]
    assert.equal(clip.duration,16)
    const mixer=new T.AnimationMixer(scene)
    mixer.clipAction(clip).setLoop(T.LoopOnce,1).play().clampWhenFinished=true
    const reg={},holder=new T.Group()
    if(full){
      const {info}=full
      for(const id of ['Windlass','Bucket','BucketFork','BucketWater','Bail','CisternWater','Palm_L','Palm_R',...info.paper.map(p=>p[0]),...info.ribbons.map(p=>p[0])]){
        reg[id]=new T.Group()
        holder.add(reg[id])
      }
      reg.Bucket.position.fromArray(info.winch.bucket)
      for(const jet of info.jets)reg['Palm_'+jet.key].position.fromArray(jet.pivot)
      reg.Windlass.position.fromArray(info.winch.axle)
      reg.BucketFork.position.fromArray(info.winch.hinge)
      reg.CisternWater.position.set(0,20.99,-11.1)
    }
    const simulation=full?waterTheatre({registry:reg,group:holder,info:full.info},common()):null
    reg.StandingRope=holder.getObjectByName('StandingRope')
    const offset=new T.Vector3(...meta.offset)
    let error=0,angle=0,scale=0,minH=Infinity,maxH=-Infinity,tilt=0
    for(let i=0;i<=384;i++){
      mixer.setTime(i/24)
      const b=get('Bucket')
      minH=Math.min(minH,b.position.y);maxH=Math.max(maxH,b.position.y);tilt=Math.max(tilt,b.quaternion.angleTo(new T.Quaternion()))
      if(simulation){
        simulation.update(12+i/24)
        for(const id of ['StandingRope','Bail','Bucket','BucketFork','Windlass','CisternWater']){
          const actual=get(id),expected=reg[id]
          error=Math.max(error,actual.position.distanceTo(expected.position.clone().add(offset)))
          angle=Math.max(angle,actual.quaternion.clone().normalize().angleTo(expected.quaternion.clone().normalize()))
          scale=Math.max(scale,actual.scale.distanceTo(expected.scale))
        }
      }
    }
    Object.assign(detail,{frames:385,minH,maxH,tilt,seconds:clip.duration})
    if(simulation)Object.assign(detail,{translationError:error,angleError:angle,scaleError:scale})
    console.log(detail)
    assert(minH<1.2&&maxH>23.6&&tilt>1.74)
    assert(error<.00005&&angle<.00005&&scale<.00005,'动作曲线与实景不同步')
  }
  console.log(file,meta.groups.length,'组',meta.parts.length,'件',triangles,'面')
}
await mkdir('data/qa/validation',{recursive:true})
await writeFile('data/qa/validation/exchange-check.json',JSON.stringify(summary,null,2)+'\n')
