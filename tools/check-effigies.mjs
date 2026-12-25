// 从实际压缩模型读取绸带形态键。对吊点、双层行波、长竿和灯笼之间的间距逐时取样。
import {readFile,writeFile,mkdir} from 'node:fs/promises'
import {createHash} from 'node:crypto'
import {strict as assert} from 'node:assert'
import * as T from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js'
import {buildParts} from '../src/assembly.js'
import {waterTheatre} from '../src/mechanics.js'
import {common,vector} from '../src/data.js'
const preview=process.argv.includes('--pilot')
const compiler=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder)
const unpack=async key=>{
  const f=await readFile('public/models/'+key+'.glb')
  const g=await compiler.parseAsync(f.buffer.slice(f.byteOffset,f.byteOffset+f.byteLength),'')
  g.scene.updateMatrixWorld(true);return g.scene
}
const [song,kit,modelData,skeleton]=await Promise.all([unpack('song'),unpack('kit'),readFile('public/models/song.json','utf8'),readFile('data/assets/motion/song.json','utf8')])
const isrc=JSON.parse(modelData),target=JSON.parse(skeleton),u=common()
const model=buildParts([song,isrc,null],kit,{},u,'song'),rig=waterTheatre(model,u)
const r=model.registry,info=model.info
assert.equal(info.ribbons.length,16)
assert.deepEqual(info.ribbons.map(q=>q[1]),info.paper.map(q=>q[1]))
const programs=info.ribbons.map(o=>o[2])
assert.equal(new Set(programs).size,8)
assert(programs.every(v=>programs.filter(n=>n===v).length===2))
rig.update(0)
const objects=[],details={},offsets=[]
const totalTris=node=>{
  let n=0;node.traverse(o=>{if(o.isMesh)n+=o.geometry.index.count/3});return n
}
for(const key of ['Manjusri','Samantabhadra','BlueLion','WhiteElephant','Palm_L','Palm_R','Halo_L','Halo_R']){
  details[key]=totalTris(model.geo.getObjectByName(key))
}
let error=0,anchor=0,shapeError=0,rootError=0,tipFlex=0
for(let i=0;i<16;i++){
  const [tag,c]=info.paper[i],a=r[tag],b=r[info.ribbons[i][0]]
  a.quaternion.identity();b.quaternion.identity()
  const strands=[]
  let joint=Infinity
  for(let obj of [a,b]){
    obj.updateWorldMatrix(true,true)
    obj.traverse(m=>{
      if(!m.isMesh)return
      const g=m.geometry,v=g.attributes.position
      const shapes=g.morphAttributes.position||[],rel=g.morphTargetsRelative
      if(obj===b)assert.equal(shapes.length,2,'绸带的两个行波未写入压缩模型')
      const pos=new T.Vector3(),delta=new T.Vector3(),rot=new T.Matrix3().setFromMatrix4(m.matrixWorld)
      const pts=[]
      for(let j=0;j<v.count;j++){
        pos.fromBufferAttribute(v,j).applyMatrix4(m.matrixWorld).sub(a.position)
        joint=Math.min(joint,pos.length())
        const coeff=[]
        for(const vec of shapes){
          delta.fromBufferAttribute(vec,j)
          if(!rel)delta.sub(new T.Vector3().fromBufferAttribute(v,j))
          delta.applyMatrix3(rot)
          if(Math.abs(pos.x)<.168)rootError=Math.max(rootError,delta.length())
          tipFlex=Math.max(tipFlex,delta.length())
          coeff.push(...delta.toArray())
        }
        if(Math.abs(pos.x)>.49||pos.y<-1.876)pts.push(...pos.toArray(),...coeff)
      }
      if(pts.length)strands.push({m,pts:new Float32Array(pts),n:3+3*shapes.length})
    })
  }
  anchor=Math.max(joint,anchor)
  const deck=i%8>>1
  const span=4.55-.43*deck,toward=i%2===0?-1:1
  const report={program:programs[i],body:totalTris(a),silk:totalTris(b),shaft:5,light:5,tassel:5,shapeRange:[1,-1]}
  objects.push({tag,a,b,strands,y:c[1],h:c[0]-Math.sign(c[0])*22.9,span,toward,report})
}
const rate=preview?12:48
for(let frame=0;frame<=16*rate;frame++){
  rig.update(frame/rate)
  for(const {tag,a,b,strands,y,h,span,toward,report} of objects){
    const q=a.quaternion
    error=Math.max(error,1-Math.abs(q.dot(b.quaternion)))
    const [u,v]=b.userData.wave
    const f=frame/rate*24
    if(Number.isInteger(f)){
      const expected=target.waves[b.name.slice('pivot_'.length)]?.[f]
      assert(expected,'绸带缺少对应帧 '+b.name+' / '+f)
      shapeError=Math.max(shapeError,Math.abs(expected[0]-u),Math.abs(expected[1]-v))
    }
    const matrix=new T.Matrix4().makeRotationFromQuaternion(q).elements
    const [xx,xy,xz,,yx,yy,yz,,zx,zy,zz]=matrix
    report.shapeRange=[Math.min(report.shapeRange[0],u,v),Math.max(report.shapeRange[1],u,v)]
    for(const {m,pts:p,n} of strands){
      if(n>3){
        const w=m.morphTargetInfluences
        assert(w[0]===u&&w[1]===v)
      }
      for(let j=0;j<p.length;j+=n){
        let X=p[j],Y=p[j+1],Z=p[j+2]
        if(n>3){X+=u*p[j+3]+v*p[j+6];Y+=u*p[j+4]+v*p[j+7];Z+=u*p[j+5]+v*p[j+8]}
        const x=h+xx*X+yx*Y+zx*Z,z=xz*X+yz*Y+zz*Z
        const t=-(xy*X+yy*Y+zy*Z)
        if(Math.abs(x)<.9)report.shaft=Math.min(report.shaft,Math.sqrt(x*x+z*z)-(.262-.007*Math.floor((y-t-1.647)/1.926)))
        const off=x-toward*span
        if(Math.abs(off)<1.1){
          const key=n>3?'streamer':'clothing'
          const d=Math.sqrt(off*off+z*z)
          const gap=t<.923?d-.327:t<2.15?d-.111:5
          if(gap<(report[key]?.gap??5))report[key]={gap,frame,t,off,z,X,Y,Z,mat:m.material?.name}
          if(t<.923)report.light=Math.min(report.light,d-.327)
          if(t>.771&&t<2.15)report.tassel=Math.min(report.tassel,d-.111)
        }
      }
    }
  }
}
const entries=objects.map(o=>o.report)
for(let [i,x] of entries.entries())console.log(i,x.program,[x.shaft,x.light,x.tassel].map(k=>k.toFixed(3)).join(' / '))
const minGap=Math.min(...entries.flatMap(x=>[x.shaft,x.light,x.tassel]))
const summary={model:createHash('sha256').update(await readFile('public/models/song.glb')).digest('hex'),details,steps:rate*16+1,rate,anchor,shapeError,rootError,tipFlex,error,minGap,entries}
console.log(details,{anchor,shapeError,rootError,tipFlex,error,minGap})
assert(shapeError<.000001&&error<1e-6&&anchor<.033&&rootError<.001&&tipFlex>.132&&tipFlex<.42)
assert(entries.every(k=>k.body>12000&&k.silk>1800&&k.shapeRange[0]<-.57&&k.shapeRange[1]>.57))
if(!preview)assert(minGap>.02,'吊杆、挂灯与纸偶之间的净距不足')
await mkdir('data/qa/validation',{recursive:true})
await writeFile('data/qa/validation/'+(preview?'preview-':'')+'effigies.json',JSON.stringify(summary,null,2))

