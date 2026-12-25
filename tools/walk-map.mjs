// 从三维模型切出行人高度的水平投影。两侧人群、悬灯与灯柱均取渲染时的实例变换。
import * as T from 'three'
import {readFile,writeFile,mkdir} from 'node:fs/promises'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js'
import {buildParts} from '../src/assembly.js'
import {common} from '../src/data.js'
import {strict as assert} from 'node:assert'
import {createHash} from 'node:crypto'
import {fileURLToPath} from 'node:url'
process.chdir(fileURLToPath(new URL('../',import.meta.url)))
const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder)
const hashes={}
const get=async file=>{
  const b=await readFile('public/models/'+file)
  hashes[file]=createHash('sha256').update(b).digest('hex')
  return b
}
const load=async id=>{
  const b=await get(id+'.glb')
  const {scene}=await loader.parseAsync(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),'')
  scene.updateMatrixWorld(true)
  return scene
}
const kit=await load('kit')
const n=10,x0=-27.4,z0=-26,w=549,h=891,low=.072,high=2.1
const a=new T.Vector3(),b=new T.Vector3(),c=new T.Vector3()
const grid=new Uint8Array(w*h)
const vmin=Math.min,vmax=Math.max,round=Math.round
const ix=x=>round((x-x0)*n),iz=z=>round((z-z0)*n)
function slice(points,y,sign){
  const out=[]
  let q=points.at(-1)
  for(const p of points){
    const outSide=(p.y-y)*sign<0
    if(outSide!==((q.y-y)*sign<0))out.push(q.clone().lerp(p,(y-q.y)/(p.y-q.y)))
    if(!outSide)out.push(p)
    q=p
  }
  return out
}
let count=0
function mark(){
  const bottom=vmin(a.y,b.y,c.y),top=vmax(a.y,b.y,c.y)
  if(top<low||bottom>high||vmax(a.z,b.z,c.z)<z0-.1||vmin(a.z,b.z,c.z)>63.1||vmax(a.x,b.x,c.x)<x0-.1||vmin(a.x,b.x,c.x)>27.5)return
  let poly=[a,b,c]
  if(bottom<low)poly=slice(poly,low,1)
  if(top>high)poly=slice(poly,high,-1)
  if(poly.length<3)return
  count++
  let from=h,to=-1
  for(const p of poly){const z=iz(p.z);from=vmin(from,z);to=vmax(to,z)}
  // 扫描每条横带的上下沿，亦保留折线顶点，竖柱和共线边不会因面积接近零而消失。
  for(let j=vmax(0,from);j<=vmin(h-1,to);j++){
    const l=z0+(j-.5)/n,r=z0+(j+.5)/n
    let left=w,right=-1,q=poly.at(-1)
    for(const p of poly){
      if(iz(p.z)===j){const x=ix(p.x);left=vmin(left,x);right=vmax(right,x)}
      if(iz(p.z)!==iz(q.z)){
        const dz=q.z-p.z
        if(vmin(p.z,q.z)<l&&vmax(p.z,q.z)>=l){
          const x=ix(p.x+(q.x-p.x)*(l-p.z)/dz)
          left=vmin(left,x);right=vmax(right,x)
        }
        if(vmin(p.z,q.z)<=r&&vmax(p.z,q.z)>r){
          const x=ix(p.x+(q.x-p.x)*(r-p.z)/dz)
          left=vmin(left,x);right=vmax(right,x)
        }
      }
      q=p
    }
    if(right>=0&&left<w)grid.fill(1,j*w+vmax(0,left),j*w+vmin(w,right+1))
  }
}
const mx=new T.Matrix4(),world=new T.Matrix4(),bb=new T.Box3()
function scan(o){
  if(!o.isMesh||o.name==='GroundContact')return
  const g=o.geometry,pos=g.attributes.position,index=g.index
  if(!g.boundingBox)g.computeBoundingBox()
  const tris=(index||pos).count
  for(let i=0;i<(o.isInstancedMesh?o.count:1);i++){
    if(o.isInstancedMesh){o.getMatrixAt(i,mx);world.multiplyMatrices(o.matrixWorld,mx)}
    else world.copy(o.matrixWorld)
    bb.copy(g.boundingBox).applyMatrix4(world)
    if(bb.min.y>high||bb.max.y<low||bb.min.x>27.5||bb.max.x< -27.5||bb.min.z>63.1||bb.max.z< -26.1)continue
    for(let k=0;k<tris;k+=3){
      a.fromBufferAttribute(pos,index?index.getX(k):k).applyMatrix4(world)
      b.fromBufferAttribute(pos,index?index.getX(k+1):k+1).applyMatrix4(world)
      c.fromBufferAttribute(pos,index?index.getX(k+2):k+2).applyMatrix4(world)
      mark()
    }
  }
}
function footprint(){
  const result=[]
  let head=-1
  for(let i=0;i<=grid.length;i++){
    if(grid[i]&&head===-1)head=i
    else if(!grid[i]&&head>=0){result.push(head,i-head);head=-1}
  }
  return result
}
const regions={n,x0,z0,w,h,low,high,hashes,parts:{}}
await mkdir('data/qa/validation',{recursive:true})
for(const key of ['city','song']){
  count=0
  grid.fill(0)
  const [source,body]=await Promise.all([load(key),get(key+'.json')])
  const data=JSON.parse(body),model=buildParts([source,data,null],kit,{},common(),key)
  model.group.updateMatrixWorld(true)
  model.group.traverse(scan)
  if(key==='song'){
    // 池水、悬桶行程与竿顶牵索端部均不开放进入。
    for(let j=0;j<h;j++)for(let i=0;i<w;i++){
      const x=x0+i/n,z=z0+j/n
      if(data.info.jets.some(({pool})=>Math.hypot(pool[0]-x,pool[2]-z)<1.87)||Math.abs(x)<2.22&&Math.abs(z+15.66)<1.27)grid[j*w+i]=1
    }
  }
  regions.parts[key]=footprint()
  const used=grid.reduce((a,b)=>a+b,0)
  assert(count>3000&&used>800)
  console.log(key,count,'处三角形投影',used,'个占用格',regions.parts[key].length/2,'段')
}
const text=JSON.stringify(regions)
if(process.argv.includes('--check'))assert.equal(await readFile('src/street-map.json','utf8'),text)
else await writeFile('src/street-map.json',text)
console.log('地面数据',text.length,'字节')
