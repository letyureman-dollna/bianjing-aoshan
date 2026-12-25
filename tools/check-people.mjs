// 在实际压缩原型上模拟镜头往返。每种精度每一帧合起来必须与原始名册完全相符。
import * as T from 'three'
import {strict as assert} from 'node:assert'
import {readFile,writeFile,mkdir} from 'node:fs/promises'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js'
import {buildParts} from '../src/assembly.js'
import {common} from '../src/data.js'
import {chapters} from '../src/chapters.js'
const decoder=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder)
const b=await readFile('public/models/kit.glb')
const kit=(await decoder.parseAsync(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),'')).scene
kit.updateMatrixWorld(true)
const matrix=new T.Matrix4()
const report={prototypes:[],tests:[]}
for(const item of kit.children){
  if(!/^Visitor_/.test(item.name))continue
  const far=kit.getObjectByName('Far'+item.name)
  assert(far)
  const [min,max]=[new T.Box3().setFromObject(far,true),new T.Box3().setFromObject(item,true)]
  assert(Math.abs(min.max.y-max.max.y)<.137,item.name+' 的远近高度不一致')
  let faces=0,uv=0,dark=0,low=0
  item.traverse(o=>{
    if(!o.isMesh)return
    const g=o.geometry
    assert.equal(g.attributes._relief.count,g.attributes.position.count)
    assert.equal(g.attributes._relief.itemSize,2)
    for(let j=0;j<g.attributes.position.count;j++)if(g.attributes._relief.getX(j)>.6)dark++
    faces+=g.index.count/3
    if(o.material.name==='kasaya'&&g.attributes.uv)uv+=g.index.count/3
  })
  far.traverse(o=>{if(o.isMesh)low+=o.geometry.index.count/3})
  assert(faces>15000&&low<1250&&uv>41&&dark>76,JSON.stringify({name:item.name,faces,low,uv,dark}))
  report.prototypes.push({id:item.name,faces,low,uv,dark})
}
assert.deepEqual(report.prototypes.map(v=>v.id).sort(),Array.from({length:12},(_,i)=>'Visitor_'+String(i).padStart(2,'0')))
for(const scene of ['city','song']){
  const data=JSON.parse(await readFile('public/models/'+scene+'.json','utf8'))
  const m=buildParts([new T.Group(),{info:{visitors:data.info.visitors||[]},lamps:[],points:[],lights:[]},null],kit,{},common(),scene)
  const objects=m.group.children.filter(o=>o.isInstancedMesh&&/^(Far)?Visitor_/.test(o.name))
  const size=(data.info.visitors||[]).length
  if(!size)continue
  const cam=new T.PerspectiveCamera(43,16/9,.1,218)
  const path=chapters[scene==='city'?'song':scene].views
  const sample=path.flatMap(({eye,look,fov})=>[
    [eye,look,fov],[eye,look,24],[eye,look,65]
  ])
  const roster=new Map()
  function register(o,i,seen){
    o.getMatrixAt(i,matrix)
    const key=o.name.replace(/^Far/,'')+matrix.elements.join('/')
    seen.set(key,1+(seen.get(key)||0))
  }
  for(const o of objects)for(let i=0;i<o.count;i++)register(o,i,roster)
  assert.equal(Array.from(roster.values()).reduce((s,v)=>s+v,0),size)
  const near=[]
  let peakTris=0
  for(let i=0;i<53;i++){
    const a=i*Math.PI*2/52
    sample.push([[14*Math.sin(a),5.118+3.6*Math.cos(a*3),14*Math.cos(a)+4],[Math.sin(a)*10,5,2+Math.cos(a)*7],31+Math.sin(a)*10])
  }
  sample.push([[0,2,173],[0,2,9],70])
  for(const [eye,look,fov] of sample){
    cam.fov=fov;cam.updateProjectionMatrix()
    cam.position.fromArray(eye);cam.lookAt(...look);cam.updateMatrixWorld()
    m.levels(cam)
    const seen=new Map()
    let n=0,t=0
    for(const o of objects){
      const distant=o.name.startsWith('Far')
      if(!distant)n+=o.count
      t+=o.count*o.geometry.index.count/3
      for(let i=0;i<o.count;i++){
        assert.equal(o.geometry.attributes.order.getX(i),o.name.includes('Visitor')?-2:0)
        register(o,i,seen)
      }
    }
    assert.deepEqual(seen,roster)
    near.push(n);peakTris=Math.max(t,peakTris)
  }
  assert.equal(near.at(-1),0)
  const rec={scene,size,frames:sample.length,nearMax:Math.max(...near),peakTris,views:path.map((v,i)=>[v.title,near[3*i]])}
  report.tests.push(rec)
  console.log(scene,size,rec.frames,rec.nearMax,peakTris)
}
await mkdir('data/qa/validation',{recursive:true})
await writeFile('data/qa/validation/people.json',JSON.stringify(report,null,2))
