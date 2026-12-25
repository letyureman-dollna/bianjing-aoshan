// 主作品保留全部绘制细节。这里单独为交换模型焊接同坐标顶点、简化索引并重算折角法线。
import * as T from 'three'
import {MeshoptSimplifier} from 'meshoptimizer'
import {strict as assert} from 'node:assert'
await MeshoptSimplifier.ready

export function flatten(object,origin=[0,0,0],split=false,select=null){
  const blocks=new Map(),v=new T.Vector3()
  object.traverse(o=>{
    if(!o.isMesh)return
    const mat=split?o.material.name:'clay'
    if(select&&!select.include(o.material.name))return
    if(!blocks.has(mat))blocks.set(mat,{p:[],i:[],keys:new Map()})
    const {p,i,keys}=blocks.get(mat),a=o.geometry.getAttribute('position')
    const remap=new Uint32Array(a.count)
    for(let j=0;j<a.count;j++){
      v.fromBufferAttribute(a,j).applyMatrix4(o.matrixWorld)
      const x=v.x-origin[0],y=v.y-origin[1],z=v.z-origin[2]
      const key=Math.round(x*1e5)+','+Math.round(y*1e5)+','+Math.round(z*1e5)
      if(!keys.has(key)){keys.set(key,p.length/3);p.push(x,y,z)}
      remap[j]=keys.get(key)
    }
    const list=o.geometry.index?.array
    for(let j=0;j<(list?.length||a.count);j+=3){
      const a=remap[list?list[j]:j],b=remap[list?list[j+1]:j+1],c=remap[list?list[j+2]:j+2]
      if(a!==b&&b!==c&&c!==a)i.push(a,b,c)
    }
  })
  const out=[]
  for(const [mat,block] of blocks){
    block.keys.clear()
    const p=new Float32Array(block.p),i=new Uint32Array(block.i)
    const keep=select?filterParts(p,i,select.keep):i
    if(keep.length)out.push({mat,p,i:keep})
  }
  return out
}

// 以整件为单位取出木柜与支架，避免截断半根梁或把通往山前的管道一并输出。
function filterParts(p,i,keep){
  const parents=new Uint32Array(p.length/3)
  for(let j=0;j<parents.length;j++)parents[j]=j
  function root(a){
    let v=a
    while(v!==parents[v])v=parents[v]
    while(a!==v){const next=parents[a];parents[a]=v;a=next}
    return v
  }
  for(let j=0;j<i.length;j+=3){
    const r=root(i[j])
    parents[root(i[j+1])]=r;parents[root(i[j+2])]=r
  }
  const ok=new Map(),bounds=new Map()
  for(let j=0;j<parents.length;j++){
    const r=root(j)
    if(!bounds.has(r))bounds.set(r,[Infinity,Infinity,Infinity,-Infinity,-Infinity,-Infinity])
    const b=bounds.get(r)
    for(let k=0;k<3;k++){b[k]=Math.min(b[k],p[3*j+k]);b[k+3]=Math.max(b[k+3],p[3*j+k])}
  }
  for(const [id,b] of bounds)ok.set(id,keep(b))
  const take=[]
  for(let j=0;j<i.length;j+=3)if(ok.get(root(i[j])))take.push(i[j],i[j+1],i[j+2])
  return new Uint32Array(take)
}

function soften(p,i,crease){
  const groups=[],vertices=[],normals=[],idx=[],seen=new Set()
  const a=new T.Vector3(),b=new T.Vector3(),c=new T.Vector3()
  const minDot=Math.cos(T.MathUtils.degToRad(crease))
  for(let j=0;j<i.length;j+=3){
    const key=[i[j],i[j+1],i[j+2]].sort((x,y)=>x-y).join('.')
    if(seen.has(key))continue
    seen.add(key)
    a.fromArray(p,3*i[j]);b.fromArray(p,3*i[j+1]);c.fromArray(p,3*i[j+2])
    const normal=b.sub(a).cross(c.sub(a))
    if(normal.lengthSq()<1e-19)continue
    normal.normalize()
    for(let k=j;k<j+3;k++){
      const v=i[k],choices=groups[v]??=[]
      let s=choices.find(f=>f.ref.dot(normal)>minDot)
      if(!s){
        s={ref:normal.clone(),index:vertices.length/3,n:new T.Vector3()}
        vertices.push(p[v*3],p[v*3+1],p[v*3+2]);choices.push(s)
        normals.push(s.n)
      }
      s.n.add(normal);idx.push(s.index)
    }
  }
  const n=new Float32Array(normals.length*3)
  for(let k=0;k<normals.length;k++)normals[k].normalize().toArray(n,k*3)
  return {p:new Float32Array(vertices),n,i:vertices.length/3>65534?new Uint32Array(idx):new Uint16Array(idx)}
}

export function refine({mat,p,i},target,crease=44,error=.055){
  const n=i.length/3
  const aim=Math.min(n,Math.max(4,Math.round(target)))
  let result=aim<n?MeshoptSimplifier.simplify(i,p,3,aim*3,error,['Prune'])[0]:i
  if(result.length<3)result=i
  const [map,size]=MeshoptSimplifier.compactMesh(result)
  const xyz=new Float32Array(size*3)
  for(let k=0;k<map.length;k++)if(map[k]<size){
    for(let q=0;q<3;q++)xyz[map[k]*3+q]=p[k*3+q]
  }
  const part=soften(xyz,result,crease)
  assert(part.p.length>0&&part.p.length===part.n.length)
  return {mat,...part,raw:n}
}
