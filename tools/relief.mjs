// 离线生成局部环境遮蔽。对静态部件在同一空间求交，运动部件独立烘焙以免鬼影。
import {execFileSync} from 'node:child_process'
import {mkdir,readFile,writeFile,stat} from 'node:fs/promises'
import {createHash} from 'node:crypto'
import {strict as assert} from 'node:assert'
import {availableParallelism} from 'node:os'
const cache='data/qa/relief/'
const program=cache+'cast'
const sha=b=>createHash('sha256').update(b).digest('hex')
export async function relief(d,name){
  const groups=[]
  if(name==='kit'){
    for(const n of d.getRoot().listNodes())if(n.getName().startsWith('Eave_'))groups.push([n.getName().startsWith('Eave_End')?.083:.174,n.getName()])
    for(let j=0;j<3;j++)for(let k=1;k<=3;k++)groups.push([.158,'Seat_'+j+'_0_'+k])
    for(let j=0;j<3;j++)for(let k=1;k<=3;k++)groups.push([.158,'Lantern_'+j+'_0_'+k])
    for(let i=0;i<12;i++)groups.push([.108,'Visitor_'+String(i).padStart(2,'0')])
  }
  if(name==='song'){
    groups.push([.429,'Manjusri','BlueLion','Lotus_L','Halo_L'],[.444,'Samantabhadra','WhiteElephant','Lotus_R','Halo_R'])
    for(const s of ['L','R']){
      groups.push([.142,'Palm_'+s])
      groups.push([.241,'Head_'+s,'DragonCrest_'+s,'Dragon_'+s,'DragonPaws_'+s,'DragonWicks_'+s,'DragonFrame_'+s])
    }
    groups.push([.225,'ImmortalSilk'],[.115,'Windlass'],[.058,'Bucket'],[.059,'Bail'],[.063,'BucketFork'],[.063,'HoistBearings'],
        [.119,'Gates'],[.128,'GateDepth'],[.12,'CentralTribune'],[.15,'JadePavilion'],[.171,'InnerRoofs'],[.121,'Skeleton'],[.087,'VotiveLantern'])
    for(let i=0;i<16;i++)groups.push([.163,'Paper_'+i],[.117,'SleeveWind_'+i])
  }
  if(!groups.length)return
  await mkdir(cache,{recursive:true})
  const src='tools/relief.cpp'
  const compiler=process.env.CXX||'c++'
  const exe=(await stat(program).catch(()=>null))
  if(!exe||exe.mtimeMs<(await stat(src)).mtimeMs)execFileSync(compiler,['-std=c++17','-O3','-ffast-math',src,'-o',program])
  const key=sha(await readFile(src)),threads=Math.min(9,Math.max(2,availableParallelism()-3))
  const samples=Number(process.env.OCCLUSION_RAYS||80)
  const root=d.getRoot(),chunks=[],nodes=new Map(root.listNodes().map(n=>[n.getName(),n]))
  let total=0
  for(const [r,...list] of groups){
    let verts=0,count=0
    const segments=[]
    for(const id of list){
      const m=nodes.get(id)
      assert(m,'找不到部件 '+id)
      const t=m.getWorldTranslation()
      assert(m.getWorldScale().every(v=>Math.abs(v-1)<1e-5))
      assert(Math.abs(m.getWorldRotation()[3])>.99999)
      for(const prim of m.getMesh().listPrimitives()){
        const positions=prim.getAttribute('POSITION'),normals=prim.getAttribute('NORMAL'),indices=prim.getIndices()
        segments.push({prim,t,positions,normals,indices})
        verts+=positions.getCount();count+=indices.getCount()
      }
    }
    const input=Buffer.alloc(8+24*verts+4*count),h=new Uint32Array(input.buffer,input.byteOffset,2)
    h[0]=verts;h[1]=count/3
    const vert=new Float32Array(input.buffer,input.byteOffset+8,6*verts)
    const index=new Uint32Array(input.buffer,input.byteOffset+8+24*verts,count)
    let n=0,p=0
    for(const {positions,normals,t,indices} of segments){
      const vs=positions.getArray(),ns=normals.getArray()
      assert(vs instanceof Float32Array&&ns instanceof Float32Array)
      for(const v of indices.getArray())index[p++]=n+v
      for(let j=0;j<vs.length;j+=3,n++){
        for(let k=0;k<3;k++){vert[6*n+k]=vs[j+k]+t[k];vert[6*n+k+3]=ns[j+k]}
      }
    }
    const digest=createHash('sha256').update(key+'-'+samples+'-'+r).update(input).digest('hex')
    const filename=cache+digest+'.bin'
    let buf=await readFile(filename).catch(()=>null)
    if(buf?.length!==verts*2){
      console.log('CAST',list[0],verts,samples,r)
      buf=execFileSync(program,[String(samples),String(threads),String(r)],{input,maxBuffer:32*1024*1024})
      assert.equal(buf.length,verts*2)
      await writeFile(filename,buf)
    }
    let at=0
    for(const {prim,positions} of segments){
      const end=at+2*positions.getCount()
      const data=new Uint8Array(buf.subarray(at,end))
      const a=d.createAccessor().setType('VEC2').setArray(data).setNormalized(true).setBuffer(positions.getBuffer())
      prim.setAttribute('_RELIEF',a)
      at=end
    }
    const mean=buf.reduce((s,v)=>s+v,0)/buf.length/255
    assert(mean>.005&&mean<.98)
    chunks.push({parts:list,vertices:verts,triangles:count/3,radius:r,samples,mean,signature:digest,output:sha(buf)})
    total+=verts
  }
  console.log('RELIEF',chunks.length,'groups',total,'vertices')
  await writeFile('data/qa/validation/relief-'+name+'.json',JSON.stringify({vertices:total,samples,hemispheres:2,chunks},null,2))
}
