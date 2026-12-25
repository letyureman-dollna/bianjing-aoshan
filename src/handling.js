import * as T from 'three'
import {closeupsFor} from './closeups.js'
import {cycle} from './mechanics.js'
const {PI,atan2,sin,cos,min,max,hypot}=Math
const clamp=v=>max(0,min(1,v))
const inverseSmooth=v=>.5-sin(Math.asin(1-2*clamp(v))/3)
const screenPoint=(camera,x,y,z)=>{
  const p=new T.Vector3(x,y,z).project(camera)
  return [(p.x+1)*innerWidth/2,(1-p.y)*innerHeight/2,p.z]
}

// 直接拾取辘轳的两个圆面，沿模型自己的轴转动。横轴则按屏幕上的轴线抓取。
export function manualDrive(canvas,camera,api){
  const state=api.state
  const v=new T.Vector2(),ray=new T.Raycaster(),hit=new T.Vector3(),plane=new T.Plane()
  let action=null,tap=null
  const key=()=>state.index===5?'lift':state.index===9?'fork':null
  function handDrive(x,y,engaged=false){
    const w=api.model().info.winch
    v.set(2*x/innerWidth-1,1-2*y/innerHeight)
    ray.setFromCamera(v,camera)
    if(Math.abs(ray.ray.direction.x)<.049)return null
    const tilt=cycle(api.time()).pour*1.771,angle=tilt+w.handleStart
    for(const offset of engaged?[w.grip[0]]:[w.grip[0],1.834,1.959,2.291]){
      plane.setComponents(1,0,0,-offset)
      if(!ray.ray.intersectPlane(plane,hit))continue
      const py=hit.y-w.hinge[1],pz=hit.z-w.hinge[2]
      const current=atan2(pz,py),r=hypot(py,pz)
      if(engaged)return {angle:current}
      const radius=offset===1.834?min(.607,max(.114,r)):.601
      if(hypot(py-radius*cos(angle),pz-radius*sin(angle))<.128){
        const q=handDrive(x,y,true)
        return q&&{...q,kind:'fork',tip:tilt}
      }
    }
    return null
  }
  function dial(x,y,base,side){
    v.set(2*x/innerWidth-1,1-2*y/innerHeight)
    ray.setFromCamera(v,camera)
    if(Math.abs(ray.ray.direction.x)<.05)return null
    const order=side?[side]:camera.position.x>0?[1,-1]:[-1,1]
    for(const direction of order){
      plane.setComponents(1,0,0,-base[0]-direction*1.586)
      if(!ray.ray.intersectPlane(plane,hit))continue
      const a=hit.y-base[1],b=hit.z-base[2]
      const r=hypot(a,b)
      if(side||r>.2&&r<1.86)return {angle:atan2(b,a),side:direction}
    }
    return null
  }
  function grip(x,y){
    if(key()==='lift'){
      const winch=api.model().info.winch
      const value=dial(x,y,winch.axle)
      if(!value)return
      return {...value,kind:'lift',radius:winch.radius/(winch.maxHeight-winch.minHeight),base:winch.axle}
    }
    if(key()==='fork')return handDrive(x,y)
  }
  function destination(x,y){
    if(state.detail||api.guided?.())return null
    const detailTarget=()=>{
      let selected=null,best=1
      for(const d of closeupsFor(state)){
        if(!d.hit)continue
        const [X,Y,Z]=d.look
        const [sx,sy,depth]=screenPoint(camera,X,Y,Z)
        const [tx,ty]=screenPoint(camera,X,Y+d.hit,Z)
        const score=hypot(x-sx,y-sy)/max(16,hypot(tx-sx,ty-sy))
        if(depth<1&&depth> -1&&score<best){best=score;selected=d}
      }
      return selected
    }
    if(state.index!==0)return detailTarget()
    const map={
      song:[[1,-8.46,5.27,10,3.7],[2,8.46,5.27,10,3.7],[3,-10,19.34,5.1,4.66],[3,10,19.34,5.1,4.66],[4,-22.9,30.23,15,4.71],[4,22.9,30.23,15,4.71],[5,0,29.1,-3.5,4.55]],
    }
    let best=1,target=null
    for(const [i,X,Y,Z,r] of map[state.id]||[]){
      const [sx,sy,z]=screenPoint(camera,X,Y,Z)
      const [tx,ty]=screenPoint(camera,X,Y+r,Z)
      const score=hypot(x-sx,y-sy)/max(14,hypot(sx-tx,sy-ty))
      if(score<best&&z<1&&z> -1){best=score;target=i}
    }
    return target??detailTarget()
  }
  const point=e=>[e.clientX,e.clientY]
  canvas.addEventListener('pointerdown',e=>{
    if(!api.available()||action||e.button!==0||!e.isPrimary){tap=null;return}
    const [x,y]=point(e),k=grip(x,y)
    if(!k){
      const target=destination(x,y)
      tap=target===null?null:{x,y,id:e.pointerId,target}
      return
    }
    e.stopImmediatePropagation();e.preventDefault()
    canvas.setPointerCapture(e.pointerId)
    const current=cycle(api.time())
    action={...k,id:e.pointerId,play:state.play,t:api.time(),height:current.lift,changed:false}
    api.begin()
    canvas.style.cursor='grabbing'
  },true)
  canvas.addEventListener('pointermove',e=>{
    const [x,y]=point(e)
    if(!action){
      if(tap&&hypot(x-tap.x,y-tap.y)>5)tap=null
      if(!e.buttons&&api.available()){
        const k=grip(x,y),target=k?null:destination(x,y)
        canvas.style.cursor=k?'ew-resize':target!==null?'pointer':''
        const title=k?k.kind==='fork'?'沿弧线扳动摇柄，拨叉带动桶身':'沿轮缘转动辘轳':target!==null?'移至'+api.title(target):''
        if(canvas.title!==title)canvas.title=title
      }
      return
    }
    if(action.id!==e.pointerId)return
    e.stopImmediatePropagation()
    const d=action
    if(d.kind==='lift'){
      const q=dial(x,y,d.base,d.side)
      if(!q)return
      const delta=atan2(sin(q.angle-d.angle),cos(q.angle-d.angle))
      d.angle=q.angle
      if(Math.abs(delta)<.001)return
      d.height=max(api.minLift?.()??0,clamp(d.height+delta*d.radius))
      const clock=delta>0?.15+5.69*inverseSmooth(d.height):7.606+6.304*inverseSmooth(1-d.height)
      d.t=(clock+12)%16
    }else if(d.kind==='fork'){
      const q=handDrive(x,y,true)
      if(!q)return
      const delta=atan2(sin(q.angle-d.angle),cos(q.angle-d.angle))
      d.angle=q.angle
      d.tip=max(0,min(1.771,d.tip+delta))
      d.t=1.854+1.258*inverseSmooth(d.tip/1.771)
    }
    d.changed=true
    api.seek(d.t)
  },true)
  function release(e){
    if(!action){
      if(tap&&tap.id===e.pointerId&&e.type==='pointerup'&&api.available()&&hypot(e.clientX-tap.x,e.clientY-tap.y)<6)api.goto(tap.target)
      tap=null;return
    }
    if(e.pointerId!==action.id)return
    e.stopImmediatePropagation()
    const play=action.play||action.kind==='lift'&&action.changed&&action.height>.999
    action=null;canvas.style.cursor=''
    if(canvas.hasPointerCapture(e.pointerId))canvas.releasePointerCapture(e.pointerId)
    api.done(play)
  }
  for(const k of ['pointerup','pointercancel','lostpointercapture'])canvas.addEventListener(k,release,true)
}

