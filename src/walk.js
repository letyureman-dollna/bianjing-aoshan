import {eyeLevel,stops,street} from './footpaths.js'
const {sin,cos,hypot,atan2,sqrt,min,max,PI,abs}=Math
const clamp=(x,a,b)=>max(a,min(x,b))
const turn=(a,b)=>atan2(sin(b-a),cos(b-a))
const degrees=180/PI
const $=id=>document.getElementById(id)
const axes=new Set(['KeyW','KeyA','KeyS','KeyD','ArrowLeft','ArrowRight','ArrowUp','ArrowDown','ShiftLeft','ShiftRight','KeyQ','KeyE'])
function pose(s){
  const [,x,z,X,Y,Z]=s
  return {x,z,yaw:atan2(X-x,z-Z),pitch:atan2(Y-eyeLevel,hypot(Z-z,X-x))}
}
function track(points){
  const spans=[0]
  for(let i=1;i<points.length;i++){
    const [x,z]=points[i-1]
    spans.push(spans[i-1]+hypot(points[i][0]-x,points[i][1]-z))
  }
  const length=spans.at(-1)
  function at(d){
    if(d>=length)return points.at(-1)
    let i=1
    while(i<spans.length&&spans[i]<=d)i++
    const [x,z]=points[i-1],q=points[i],r=(d-spans[i-1])/(spans[i]-spans[i-1])
    return [x+(q[0]-x)*r,z+(q[1]-z)*r]
  }
  return {at,length}
}

export function walker(canvas,camera,controls,api){
  const {state,sound,reduced}=api
  const held=new Set()
  const stick=$('walkStick'),grip=$('walkGrip'),bar=$('walkStops'),note=$('walkNote')
  const on=()=>!!state.walk
  const p={x:0,z:0,yaw:0,pitch:0,steps:0}
  let lastPose=0,lastIndex=0,field,stations,destination=null,pan=null,pad=null,vx=0,vz=0
  const returnTo={},focus={
    song:[[3,'看双龙'],[1,'看指间'],[2,'看白象'],[6,'拆水路'],[3,'看龙首'],[5,'转辘轳']],
  }
  const detail=()=>focus[state.id][nearest<0?0:nearest]
  let zoom=1,dirty=false,buttons=[],nearest=-1,stepAt=0
  const speed=()=>held.has('ShiftLeft')||held.has('ShiftRight')
  const focused=()=>on()&&api.available()
  function optics(){
    const c=camera.aspect
    const fov=clamp(63+max(0,1.48-c)*17.9,61,86)*zoom
    if(camera.fov!==fov){camera.fov=fov;camera.updateProjectionMatrix()}
    camera.position.set(p.x,eyeLevel,p.z)
    controls.target.set(p.x+sin(p.yaw)*cos(p.pitch)*6,eyeLevel+sin(p.pitch)*6,p.z-cos(p.yaw)*cos(p.pitch)*6)
    camera.lookAt(controls.target);camera.updateMatrixWorld()
    p.fov=fov
    dirty=true
    api.wake()
  }
  function release(el,id){if(id!=null&&el.hasPointerCapture?.(id))el.releasePointerCapture(id)}
  function offStick(){
    const orig=pad
    pad=null
    grip.style.transform=''
    release(stick,orig?.id)
  }
  function resetHands(){
    held.clear();vx=vz=0
    const orig=pan
    pan=null
    release(canvas,orig?.id)
    offStick()
  }
  function mark(){
    let near=-1,best=1.78
    for(let i=0;i<stations.length;i++){
      const d=hypot(stations[i][1]-p.x,stations[i][2]-p.z)
      if(d<best){near=i;best=d}
    }
    if(near===nearest)return
    nearest=near
    const badge=$('walkLens')
    const [,title]=detail()
    badge.title=title+'，进入局部机位'
    badge.setAttribute('aria-label',badge.title)
    badge.querySelector('span').textContent=title
    for(let i=0;i<buttons.length;i++)buttons[i].setAttribute('aria-current',near===i?'location':'false')
  }
  function cancel(){
    destination=null;state.walkTarget=-1
    $('skipWalk').hidden=$('stopWalk').hidden=true
    $('walkHint').hidden=false
    note.textContent=''
    for(const a of buttons)a.classList.remove('travel')
  }
  function go(index,jump=false){
    if(!on()||!Number.isInteger(index)||!stations[index])return false
    lastIndex=index
    const goal=pose(stations[index])
    const isMoving=!!destination&&index===destination.index
    cancel();resetHands()
    const line=(!jump&&!reduced&&!isMoving)?field.route(p.x,p.z,goal.x,goal.z):null
    const road=line?track(line):null
    if(!road||road.length<.07){
      Object.assign(p,goal)
      zoom=1
      api.reset()
      optics();mark()
      return true
    }
    destination={road,goal,index,d:0,v:0}
    state.walkTarget=index
    $('walkHint').hidden=true
    $('skipWalk').hidden=$('stopWalk').hidden=false
    buttons[index].classList.add('travel')
    note.textContent='前往'+stations[index][0]
    return true
  }
  function enter(index){
    index??=returnTo[state.id]??0
    if(!Object.hasOwn(stops,state.id)||!api.available())return false
    if(on())return go(index,true)
    api.prepare()
    stations=stops[state.id]
    field=street(state.id);nearest=-2
    state.walk=p;lastPose=0;stepAt=0;p.steps=0
    controls.enabled=false
    document.body.classList.add('onFoot')
    canvas.style.cursor='';canvas.title=''
    $('prefs').hidden=true
    $('walkUI').hidden=false
    $('stroll').setAttribute('aria-pressed','true')
    bar.innerHTML=stations.map(([title],i)=>`<button type="button" data-stop="${i}" title="前往${title}">${title}</button>`).join('')
    buttons=[...bar.querySelectorAll('button')]
    buttons.forEach((b,i)=>b.onclick=()=>go(i))
    go(Number.isInteger(index)&&stations[index]?index:0,true)
    return true
  }
  function leave(){
    if(!on())return false
    cancel();resetHands()
    document.body.classList.remove('onFoot')
    $('walkUI').hidden=true
    $('stroll').setAttribute('aria-pressed','false')
    state.walk=null;controls.enabled=true
    api.reset();return true
  }
  function yawAndPitch(yaw,pitch,dt){
    const r=1-Math.exp(-dt*5.3)
    p.yaw+=clamp(turn(p.yaw,yaw)*r,-1.56*dt,1.56*dt)
    p.pitch+=clamp((pitch-p.pitch)*r,-.88*dt,.88*dt)
  }
  function follow(dt){
    const target=destination
    const {road,goal}=target
    const left=road.length-target.d
    const [u,v]=road.at(target.d+3.66)
    const bearing=left>.002?atan2(u-p.x,p.z-v):goal.yaw
    const mix=clamp(1-left/4.6,0,1)
    const align=mix*mix*(3-2*mix)
    const look=bearing+align*turn(bearing,goal.yaw)
    const tilt=.119+(goal.pitch-.119)*align
    yawAndPitch(look,tilt,dt)
    const rotate=max(0,cos(turn(p.yaw,bearing)))
    const limit=left<3.75?1:.21+.79*rotate
    const desired=min(speed()?5.12:2.49,sqrt(4.34*left))*limit
    target.v+=clamp(desired-target.v,-dt*4.2,dt*3.22)
    target.d=min(road.length,target.d+dt*target.v)
    ;[p.x,p.z]=road.at(target.d)
    if(target.d===road.length&&abs(turn(p.yaw,goal.yaw))<.004&&abs(p.pitch-goal.pitch)<.004){
      Object.assign(p,goal);cancel()
    }
  }
  function update(dt){
    if(!on())return false
    const beforeX=p.x,beforeZ=p.z
    if(destination){follow(dt);optics()}
    else{
      const side=Number(held.has('KeyD'))-Number(held.has('KeyA'))+(pad?.x||0)
      const front=Number(held.has('KeyW')||held.has('ArrowUp'))-Number(held.has('KeyS')||held.has('ArrowDown'))+(pad?.y||0)
      const twist=Number(held.has('ArrowRight'))-Number(held.has('ArrowLeft'))
      const tilt=Number(held.has('KeyE'))-Number(held.has('KeyQ'))
      const f=(speed()?4.6:2.25)/max(1,hypot(front,side))
      const gain=reduced?1:1-Math.exp(-dt*(front||side?12:21))
      p.yaw+=twist*dt*1.61
      p.pitch=clamp(p.pitch+tilt*dt*1.08,-1.358,1.497)
      vx+=((cos(p.yaw)*side+sin(p.yaw)*front)*f-vx)*gain
      vz+=((sin(p.yaw)*side-cos(p.yaw)*front)*f-vz)*gain
      if(hypot(vx,vz)>.007||twist||tilt){
        ;[p.x,p.z]=field.slide(p.x,p.z,vx*dt,vz*dt)
        optics()
      }
    }
    const stride=hypot(p.x-beforeX,p.z-beforeZ)
    if(stride>0){
      p.steps+=stride
      if(p.steps>stepAt+.791){
        stepAt=p.steps
        lastPose=1-lastPose
        if(sound.active)sound.foot?.(lastPose,min(1,stride/max(.001,dt)/2.25))
      }
      mark()
    }
    const changed=dirty
    dirty=false
    return changed
  }
  function key(e){
    if(!on()){
      if(e.code==='KeyG'&&stops[state.id]){if(!e.repeat)enter();return true}
      return false
    }
    if(e.code==='Escape'||e.code==='KeyG'||e.code==='Home'){
      if(!e.repeat)api.exit()
    }else if(e.code==='End'){go(lastIndex,true)}
    else if(axes.has(e.code)){
      if(!e.code.startsWith('Shift'))cancel()
      held.add(e.code)
    }else return false
    return true
  }
  function joystick(e){
    const rect=stick.getBoundingClientRect()
    let x=(e.clientX-rect.left-rect.width*.5)/(rect.width*.346)
    let y=(rect.top+rect.height*.5-e.clientY)/(rect.height*.346)
    const d=hypot(x,y)
    if(d<.118)x=y=0
    else{x/=max(1,d);y/=max(1,d)}
    pad.x=x;pad.y=y
    grip.style.transform=`translate(${x*rect.width*.294}px,${-y*rect.height*.294}px)`
  }
  stick.addEventListener('pointerdown',e=>{
    if(!focused()||pad||e.button!==0)return
    e.preventDefault()
    cancel();pad={id:e.pointerId,x:0,y:0}
    stick.setPointerCapture?.(e.pointerId)
    joystick(e)
  })
  stick.addEventListener('pointermove',e=>{if(pad&&e.pointerId===pad.id)joystick(e)})
  canvas.addEventListener('pointerdown',e=>{
    if(!focused()||pan||e.button!==0)return
    e.preventDefault();cancel()
    pan={x:e.clientX,y:e.clientY,id:e.pointerId}
    canvas.setPointerCapture(e.pointerId)
  })
  canvas.addEventListener('pointermove',e=>{
    if(!pan||pan.id!==e.pointerId||!focused())return
    const k=p.fov/(degrees*max(innerHeight,302))
    p.yaw-=(e.clientX-pan.x)*k
    p.pitch=clamp(p.pitch+(e.clientY-pan.y)*k,-1.358,1.497)
    pan.x=e.clientX;pan.y=e.clientY
    optics()
  })
  for(const ev of ['pointerup','pointercancel','lostpointercapture']){
    canvas.addEventListener(ev,e=>{if(pan&&pan.id===e.pointerId){pan=null;release(canvas,e.pointerId)}})
    stick.addEventListener(ev,e=>{if(pad&&pad.id===e.pointerId)offStick()})
  }
  canvas.addEventListener('wheel',e=>{
    if(!focused()||e.ctrlKey||e.metaKey)return
    e.preventDefault()
    zoom=clamp(zoom*Math.exp(.00086*e.deltaY*(e.deltaMode===1?16:e.deltaMode===2?700:1)),.61,1.16)
    optics()
  },{passive:false})
  window.addEventListener('keyup',e=>held.delete(e.code))
  window.addEventListener('blur',resetHands)
  document.addEventListener('visibilitychange',resetHands)
  $('stroll').onclick=()=>enter()
  $('walkLaunch').onclick=()=>enter()
  $('leaveWalk').onclick=()=>api.exit()
  $('walkLens').onclick=()=>{
    if(!focused())return
    returnTo[state.id]=nearest<0?lastIndex:nearest
    api.detail(detail()[0])
  }
  $('skipWalk').onclick=()=>go(lastIndex,true)
  $('stopWalk').onclick=()=>cancel()
  return {enter,leave,go,update,key,resetHands,pick:()=>detail()[0],resize:optics,home:()=>go(lastIndex,true),get destination(){return destination}}
}
