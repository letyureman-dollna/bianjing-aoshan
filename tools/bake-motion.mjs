// 导出与网页相同的局部轴、转角与射流顶点，供 Blender 回放。无脚本驱动依赖。
import {readFile,writeFile,mkdir} from 'node:fs/promises'
import * as T from 'three'
import {vector,common} from '../src/data.js'
import {waterTheatre} from '../src/mechanics.js'
const root='data/assets/motion/'
await mkdir(root,{recursive:true})
const u=common()
for(const key of ['song']){
 const {info}=JSON.parse(await readFile('public/models/'+key+'.json'))
 const group=new T.Group(),registry={}
 const items=info.pivots||[]
 {
   items.push(...info.paper,...(info.ribbons||[]),...info.jets.map(o=>['Palm_'+o.key,o.pivot]),['Windlass',info.winch.axle],['BucketFork',info.winch.hinge],
     ['CisternWater',[0,20.99,-11.1]],...['Bucket','Bail','BucketWater'].map(n=>[n,info.winch.bucket]))
 }
 for(const [tag,c] of items){
    const o=new T.Group();o.position.copy(vector(c));o.name=tag;registry[tag]=o;group.add(o)
 }
 const model={group,info,registry}
 const rig=waterTheatre(model,u)
 for(let k of ['StandingRope'])registry[k]=group.getObjectByName(k)
 const water=[],feeds=[],skeleton={},desc={key,fps:24,frames:385,step:1}
 for(let [tag,o] of Object.entries(registry))skeleton[tag]=[]
 for(let i=0;i<desc.frames;i+=desc.step){
   const t=i/desc.fps
   rig.update(t,false,desc.step/desc.fps)
   for(let [tag,o] of Object.entries(registry)){
     if(o.userData.wave){
       desc.waves??={}
       ;(desc.waves[tag]??=[]).push(o.userData.wave.map(v=>Number(v.toFixed(6))))
     }
     const [x,y,z]=o.position.toArray(),q=o.quaternion
     const size=o.visible?o.scale.toArray():[.00001,.00001,.00001]
     const a=[q.w,q.x,-q.z,q.y]
     const rec=skeleton[tag],last=rec.at(-1)
     if(last&&a.reduce((p,v,i)=>p+v*last[3+i],0)<0)for(let j=0;j<4;j++)a[j]*=-1
     rec.push([x,-z,y,...a,size[0],size[2],size[1]].map(v=>Number(v.toFixed(6))))
   }
   {
     const jetframe=[]
     for(const j of rig.jets){
       for(const s of j.streams){
         desc.jetSections??=s.position.count/6
         if(desc.jetSections!==s.position.count/6)throw Error('水束截面数不统一')
         const a=s.position,pts=new Float32Array(a.count*3)
         for(let n=0;n<a.count;n++){
           pts[n*3]=a.getX(n);pts[n*3+1]=-a.getZ(n);pts[n*3+2]=a.getY(n)
         }
         jetframe.push(Buffer.from(pts.buffer))
       }
     }
     water.push(...jetframe)
     if(!desc.wet)desc.wet=rig.wet.map(w=>({name:w.mesh.name,vertices:w.pos.count,indices:w.idx}))
     for(const w of rig.wet){
       const a=w.pos,pts=new Float32Array(a.count*3)
       for(let n=0;n<a.count;n++){
         pts[n*3]=a.getX(n);pts[n*3+1]=-a.getZ(n);pts[n*3+2]=a.getY(n)
       }
       feeds.push(Buffer.from(pts.buffer))
     }
   }
 }
 await writeFile(root+key+'.json',JSON.stringify({...desc,skeleton}))
 console.log(key,Object.keys(skeleton).length,'rigs',water.length,'water meshes')
 if(feeds.length)await writeFile(root+'feed.f32',Buffer.concat(feeds))
 if(water.length)await writeFile(root+'jets.f32',Buffer.concat(water))
}
