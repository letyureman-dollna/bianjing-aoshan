import {filmSample} from '../src/temporal.js'
import {chapters,order} from '../src/chapters.js'
import {route} from '../src/tour.js'
import {details,craftsmanship,closeupsFor} from '../src/closeups.js'
import {stops} from '../src/footpaths.js'
import {readdir} from 'node:fs/promises'
import {checkGround} from './check-ground.mjs'
// 循环数值核验与原点检查。全程使用网页同一批 GLB 和运动方程。
import {strict as assert} from 'node:assert'
import {readFile,writeFile,mkdir} from 'node:fs/promises'
import * as T from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js'
import {waterTheatre,cycle} from '../src/mechanics.js'
import {waterBudget} from '../src/hydraulics.js'
import {buildParts} from '../src/assembly.js'
import {common,vector} from '../src/data.js'
await mkdir('data/qa/validation',{recursive:true})
const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder)
const load=async key=>{
  const data=await readFile('public/models/'+key+'.glb')
  const f=await loader.parseAsync(data.buffer.slice(data.byteOffset,data.byteOffset+data.byteLength),'')
  f.scene.updateMatrixWorld(true)
  return f.scene
}
const json=async key=>JSON.parse(await readFile('public/models/'+key+'.json'))
const kit=await load('kit')
const report={conditions:'网页同源网格与方程，长度单位为模型米。运行数值检查，不代表历史工程可行性。'}
const exposures=Array.from({length:16},(_,i)=>filmSample(i))
for(const k of [0,1]){
  const axis=exposures.map(v=>v[k])
  assert.equal(new Set(axis).size,16)
  assert.equal(axis.reduce((a,v)=>a+v),0)
  assert(axis.every(v=>Math.abs(v)<.5))
}
assert.equal(new Set(exposures.map(([x,y])=>Math.floor(x*4)+4*Math.floor(y*4))).size,16)
report.filmSamples=exposures
const u=common()
assert.deepEqual(order,['song'])
assert.deepEqual(Object.keys(chapters),order)
assert.deepEqual(Object.keys(stops),order)
const views=chapters.song.views
assert.equal(views.length,10)
assert.equal(chapters.song.entries.length,8)
const lenses=[...details,...craftsmanship]
assert.equal(new Set(lenses.map(v=>v.id)).size,lenses.length)
assert.deepEqual((await readdir('public/models')).filter(v=>v.endsWith('.glb')).sort(),['city.glb','kit.glb','song.glb'])
for(const q of lenses){
  assert(views[q.index]&&chapters.song.entries[q.ref]&&(!q.scene||q.scene==='song'))
  assert(closeupsFor({id:'song',index:q.index}).includes(q))
  assert([...q.eye,...q.look,q.time,q.fov].every(Number.isFinite)&&q.time>=0&&q.time<=16)
}
for(const q of route){
  assert(q.scene==='song'&&views[q.view]&&q.seconds>0)
  if(q.detail)assert(lenses.some(v=>v.id===q.detail&&v.index===q.view))
}
report.catalog={main:views.length,close:lenses.length,route:route.length,stops:stops.song.length}
for(const key of ['city','song']){
  const [geo,data,light]=await Promise.all([load(key),json(key),readFile('public/models/'+key+'.irr')])
  assert.equal(light.length,96*64*104*3)
  const info=data.info
  const record=report[key]={lamps:data.lamps.length,dots:data.points.length,figures:info.visitors?.length||0}
  const entries=[...data.points,...data.lamps,...data.lights]
  for(let v of entries)assert(v.every(k=>Number.isFinite(k)||typeof k==='boolean'),key+' 坐标或属性异常')
  const seats=new Set(info.seated||[])
  const lampTypes=new Set()
  for(const [i,[x,y,z,r,style,color]] of data.lamps.entries()){
    assert(r>0&&color>=0&&color<3&&Number.isInteger(color)&&[0,1,2].includes(style))
    assert(kit.getObjectByName('Lantern_'+style+'_'+color+'_0'),key+' 缺原色灯样 '+style+'_'+color)
    // 网页四档灯骨以形制共用。每盏灯的纸色由实例属性单独指定。
    lampTypes.add((seats.has(i)?'Seat_':'Lantern_')+style+'_0')
  }
  for(const type of lampTypes)for(let level=0;level<4;level++){
    assert(kit.getObjectByName(type+'_'+level),key+' 缺灯笼原型 '+type+'_'+level)
  }
  const joints=Object.values(info.eaves||{})
  record.roofs=(info.roofs||[]).reduce((n,roof)=>n+info.eaves[roof.part].locations.length,0)
  record.fittings=0
  for(const {locations,joints:members} of joints){
    assert(locations.length&&locations.every(m=>m.length===12&&m.every(Number.isFinite)))
    for(const [kind,poses] of Object.entries(members)){
      for(let level=0;level<3;level++)assert(kit.getObjectByName('Eave_'+kind+'_'+level),key+' 缺檐口原型 '+kind)
      assert(poses.every(m=>m.length===12&&m.every(Number.isFinite)))
      record.fittings+=poses.length*locations.length
    }
  }
  record.seated=seats.size
  record.cups=0
  for(const [i,p] of data.points.entries()){
    const mount=info.wickArms?.[i]
    if(p[6]!==3&&p[6]!==4){assert(mount==null);continue}
    assert(mount?.length===3&&mount.every(Number.isInteger),key+' 灯盏缺少支脚 '+i)
    const span=Math.hypot(mount[0],mount[1]+803*p[3],mount[2])
    assert(span>1&&span<1000,key+' 灯盏支脚长度异常 '+i)
    record.cups++
  }
  assert.equal(record.cups,(info.wickArms||[]).filter(Boolean).length)
  if(key==='song'){
    const plaques=info.tablets.slice().sort((a,b)=>a[0]-b[0])
    assert.deepEqual(plaques.map(v=>v[1]),[6,3,5,5])
    assert(plaques.every(v=>v[2]>6000))
    record.inscriptions=plaques.reduce((z,p)=>z+p[1],0)
    assert.equal(info.bucketBuild.staves,16)
    assert.equal(info.windlassBuild.strands,2)
    const model=buildParts([geo,data,null],kit,{},u,key)
    const reg=model.registry
      const droplet={positions:0,visible:0,height:0,outside:0,minY:1,maxRadius:0,analyticError:0,hitError:0}
      const landing=new T.Vector3()
      record.dragonWicks=[1,2].map(k=>data.points.filter(p=>p[6]===k).length)
      record.paper=info.paper.length
      assert.equal(record.paper,16)
      for(const [tag,[x,y,z]] of info.paper){
        assert(Math.abs(x)<28&&y<38&&z===15,tag+' 吊点偏移')
        const pivot=reg[tag]
        const box=new T.Box3().setFromObject(pivot,true)
        let jointError=Infinity
        pivot.traverse(o=>{
          if(!o.isMesh)return
          const v=o.geometry.attributes.position
          const t=new T.Vector3()
          for(let i=0;i<v.count;i++){
            t.fromBufferAttribute(v,i).applyMatrix4(o.matrixWorld)
            jointError=Math.min(jointError,t.distanceTo(pivot.position))
          }
        })
        assert(jointError<.033&&box.min.y<y-2,tag+' 吊绳脱离横杆')
      }
      assert.equal(info.jets.length,2)
      const show=waterTheatre(model,u)
      const {winch:w}=info
      const journal=vector(w.journal),spindle=vector(w.hinge),pin=vector(w.driver)
      const track=[],parts=['Bucket','BucketFork','Bail','Windlass']
      let journalError=0,gripError=0,ropeAlignment=0,ropeBalance=0,tiltSamples=0,slotError=0,waterGap=0,gripSeparation=Infinity
      const shelf=new T.Box3(vector([-2.675,21.015,-12.725]),vector([2.675,22.48,-9.491]))
      for(const name of ['Skeleton','Peaks']){
        let hits=0
        geo.getObjectByName(name).traverse(o=>{
          if(!o.isMesh)return
          const q=o.geometry,v=q.attributes.position
          const tri=new T.Triangle()
          for(let k=0;k<(q.index?.count??v.count);k+=3){
            for(let [j,p] of [tri.a,tri.b,tri.c].entries())p.fromBufferAttribute(v,q.index?q.index.getX(k+j):k+j).applyMatrix4(o.matrixWorld)
            if(shelf.intersectsTriangle(tri)){
              // 柜壁的两枚出水接头允许伸入水中，保留接头以外的柜内净空。
              if(o.material.name==='gold'&&[tri.a,tri.b,tri.c].every(p=>Math.hypot(Math.abs(p.x)-2.771,p.y-21.175,p.z+11.418)<.248))continue
              if(++hits<5||hits%9===0)console.warn(name,'柜内',o.material.name,tri.getMidpoint(new T.Vector3()).toArray().map(z=>z.toFixed(3)).join(' / '))
            }
          }
        })
        assert.equal(hits,0,name+' 穿入柜内')
      }
      let total=0,maxOverlap=0,waterShapes=0,spillageFrames=0,firstDrop=0,firstCanal=0,firstInlet=0
      let maxRadius=0,maxNozzleError=0,maxWaterError=0,flow=0,off=0
      for(let step=0;step<=16*48;step++){
        const seconds=step/48
        const state=show.update(seconds,true)
        model.group.updateMatrixWorld()
        const rope=model.group.getObjectByName("StandingRope")
        const top=vector(w.axle);top.z=w.bucket[2]
        const end=new T.Vector3(0,w.bow,0).applyMatrix4(reg.Bail.matrixWorld)
        assert(Number.isFinite(rope.scale.y)&&Math.abs(rope.scale.y-top.distanceTo(end))<1e-6)
        ropeAlignment=Math.max(ropeAlignment,Math.hypot(end.x-top.x,end.z-top.z))
        ropeBalance=Math.max(ropeBalance,Math.abs(rope.scale.y+w.radius*reg.Windlass.rotation.x-(top.y-w.bow-w.minHeight)))
        const tip=reg.Bucket.rotation.x
        const a=journal.clone().applyMatrix4(reg.Bucket.matrixWorld)
        const b=journal.clone().add(pin).applyMatrix4(reg.Bucket.matrixWorld)
        const follower=pin.clone().applyMatrix4(reg.BucketFork.matrixWorld)
        const knob=vector(w.grip).applyMatrix4(reg.BucketFork.matrixWorld)
        gripSeparation=Math.min(gripSeparation,Math.hypot(knob.y-w.axle[1],knob.z-w.axle[2])-1.301-.126-.083)
        if(tip>1e-6){
          tiltSamples++
          assert(state.lift>.999999)
          journalError=Math.max(journalError,a.distanceTo(spindle))
          gripError=Math.max(gripError,b.distanceTo(follower))
        }
        if(state.lift<1){
          assert.equal(tip,0)
          slotError=Math.max(slotError,Math.abs(a.z-spindle.z),Math.abs(b.z-follower.z))
        }
        track.push({t:seconds,parts:parts.map(n=>{
          const part=reg[n]
          return [part.position.x,-part.position.z,part.position.y,part.rotation.x]
        })})
        if(step<768)total+=state.valve/48*waterBudget.oneFlow*10
        const [water,spill,trough,inlet]=show.wet
        for(let j=0;j<=inlet.cols;j++){
          const p=new T.Vector3().fromBufferAttribute(trough.pos,trough.rows*(trough.cols+1)+j)
          const q=new T.Vector3().fromBufferAttribute(inlet.pos,j)
          waterGap=Math.max(waterGap,p.distanceTo(q))
        }
        if(water.mesh.visible){
          const {pos}=water
          const inverse=reg.Bucket.matrixWorld.clone().invert()
          const local=new T.Vector3()
          for(let n=0;n<pos.count;n++){
            local.fromBufferAttribute(pos,n).applyMatrix4(inverse)
            const limit=.386+(.471-.386)*(local.y+.46)/1.04
            maxOverlap=Math.max(maxOverlap,Math.hypot(local.x,local.z)-limit,local.y-.58,-.46-local.y)
          }
        }
        for(const part of show.wet){
          assert(part.pos.array.every(Number.isFinite),'水面顶点非法')
          if(part.mesh.visible)waterShapes++
        }
        if(spill.mesh.visible){spillageFrames++;firstDrop||=seconds}
        if(trough.mesh.visible)firstCanal||=seconds
        if(inlet.mesh.visible)firstInlet||=seconds
        if(state.valve>.99)flow++
        if(state.valve<.01)off++
        assert(state.level>=0&&state.level<=1)
        for(let [i,jet] of show.jets.entries()){
          const j=info.jets[i]
          const palm=reg['Palm_'+j.key]
          assert.equal(jet.hit.length,5)
          const {cloud,parcels}=jet.spray
          const {position:pos,drop}=cloud.geometry.attributes
          assert(pos.count===860&&drop.count===pos.count)
          for(let k=0;k<pos.count;k++){
            const x=pos.getX(k),y=pos.getY(k),z=pos.getZ(k)
            const strength=drop.getZ(k)
            assert(Number.isFinite(x+y+z+strength)&&strength>=0&&strength<=1.001)
            droplet.positions++
            if(strength<.002)continue
            droplet.visible++
            const r=Math.hypot(x-jet.pool.x,z-jet.pool.z)
            if(r>1.79)droplet.outside++
            const {duration,off}=parcels[k]
            const phase=off+seconds/duration
            const age=duration*(phase-Math.floor(phase))
            const height=y-jet.pool.y-.006
            droplet.analyticError=Math.max(droplet.analyticError,Math.abs(height-4.905*age*(duration-age)))
            droplet.height=Math.max(droplet.height,height)
            droplet.minY=Math.min(droplet.minY,height)
            droplet.maxRadius=Math.max(droplet.maxRadius,r)
          }
          for(let [k,pos] of jet.hit.entries()){
            jet.impact(k,seconds,landing)
            droplet.hitError=Math.max(droplet.hitError,Math.hypot(landing.x-pos.x,landing.z-pos.z,landing.y-jet.residual[k]))
            const length=pos.distanceTo(jet.pool)
            assert(length<1.82&&Math.abs(pos.y-.321)<1e-5)
            maxRadius=Math.max(maxRadius,length)
            const expected=vector(j.tips[k]).sub(vector(j.pivot)).applyMatrix4(palm.matrixWorld)
            const actual=new T.Vector3()
            const tip=jet.streams[k].position
            for(let n=0;n<6;n++)actual.add(new T.Vector3().fromBufferAttribute(tip,n))
            maxNozzleError=Math.max(maxNozzleError,actual.multiplyScalar(1/6).distanceTo(expected))
          }
        }
        maxWaterError=Math.max(maxWaterError,Math.abs(state.level-cycle(seconds+16).level))
      }
      assert(maxNozzleError<.00001&&maxWaterError<1e-10&&flow>0&&off>0)
      assert(maxOverlap<.0021,'桶内水面越界')
      assert(firstDrop>0&&firstDrop<firstCanal&&firstCanal<firstInlet)
      assert(Math.abs(total-waterBudget.volume)<.00001)
      assert(tiltSamples>77&&gripSeparation>.04)
      assert(Math.max(journalError,gripError,slotError,ropeAlignment,ropeBalance,waterGap)<.00001)
      assert(droplet.visible>500000&&droplet.outside===0&&droplet.minY>-.00001&&droplet.height<.34)
      assert(droplet.analyticError<.000001&&droplet.hitError<.00001)
      record.droplets=droplet
      record.fork={tiltSamples,journalError,gripError,slotError,gripSeparation,ropeAlignment,ropeBalance,waterGap,tankClear:true}
      await writeFile('data/qa/validation/hoist-path.json',JSON.stringify({parts,track}))
      Object.assign(record,{budget:waterBudget,total,maxOverlap,waterShapes,spillageFrames,firstDrop,firstCanal,firstInlet})
      Object.assign(record,{samples:769,jets:10,maxRadius,maxNozzleError,maxWaterError,flow,off})
  }
  console.log(key,record)
}
report.ground=await checkGround()
console.log('步行检验',report.ground)
await writeFile('data/qa/kinematics.json',JSON.stringify(report,null,2))
