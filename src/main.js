import {closeupsFor,detailAt,detailMenu} from './closeups.js'
import {walker} from './walk.js'
import {route,gesture} from './tour.js'
import {atPair,bucketCamera} from './paired.js'
import * as T from 'three'
import {OrbitControls} from 'three/addons/controls/OrbitControls.js'
import {common,asset,bundle,hdr,loadMaps,json,vector} from './data.js'
import {makeSurfaces,makeFloor,atmosphere} from './surfaces.js'
import {buildParts,setLights,embers} from './assembly.js'
import {waterTheatre,cycle} from './mechanics.js'
import {reflectingWater,refractingWater} from './water-light.js'
import {lens} from './grade.js'
import {chapters} from './chapters.js'
import {setup,setHUD,setButtons,reading,message,cover,lost} from './ui.js'
import {waterJourney} from './water-journey.js'
import {manualDrive} from './handling.js'
import {placeNotes} from './annotations.js'
import {Soundscape} from './sound.js'
import {viewVolumes} from './volumes.js'
import {sectionBuildings} from './roof-sections.js'
const $=id=>document.getElementById(id)
const canvas=$('view')
const reduced=matchMedia('(prefers-reduced-motion: reduce)').matches
const params=new URLSearchParams(location.search)
const initial='song'
const clamp=(x,a=0,b=1)=>T.MathUtils.clamp(x,a,b)
const blend=t=>t*t*(3-2*t)
const state={detail:null,id:initial,index:0,play:true,tour:false,quality:'auto',sound:false,speed:1,reverse:0,relight:1,clean:false,busy:true,time:0}
state.guide=-1
const step=()=>route[state.guide]
let abort=false
const fatal=err=>{if(!abort){abort=true;lost(state.id,err)}}
setup()
window.addEventListener('error',e=>fatal(e.error||e.message))
window.addEventListener('unhandledrejection',e=>fatal(e.reason))
canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();fatal('图形上下文已中断，请重新载入。')})
const gate=window.lanternGate
async function start(){
  const routeIn=await gate.requested
  gate.progress('读取模型')
  const renderer=new T.WebGLRenderer({canvas,alpha:false,powerPreference:'high-performance',preserveDrawingBuffer:true})
  renderer.debug.onShaderError=(gl,pr,v,f)=>fatal(gl.getProgramInfoLog(pr)+'\n'+gl.getShaderInfoLog(v)+'\n'+gl.getShaderInfoLog(f))
  if(!renderer.extensions.has('EXT_color_buffer_float'))throw Error('浏览器未提供浮点颜色缓冲。')
  renderer.info.autoReset=false
  renderer.shadowMap.enabled=true
  renderer.shadowMap.autoUpdate=false
  renderer.shadowMap.needsUpdate=true
  renderer.shadowMap.type=T.PCFSoftShadowMap
  renderer.toneMapping=T.ACESFilmicToneMapping
  renderer.toneMappingExposure=.743
  const scene=new T.Scene()
  const camera=new T.PerspectiveCamera(40,1,.082,520)
  camera.position.set(1.25,5.09,74)
  const controls=new OrbitControls(camera,canvas)
  controls.target.set(0,15.8,0)
  controls.minDistance=1.5;controls.maxDistance=187;controls.maxPolarAngle=Math.PI*.699
  controls.enableDamping=true;controls.dampingFactor=.112;controls.rotateSpeed=.406
  controls.panSpeed=.673;controls.zoomSpeed=.89
  controls.update()
  const u=common(),sound=new Soundscape()
  scene.fog=new T.FogExp2(0x182c48,.0046)
  const fx=lens(renderer,scene,camera,u)
  const light=setLights(scene,u)
  const gallery=new Map()
  const frusta=viewVolumes()
  let ratio=innerWidth<700?1.44:1.31
  let manualPower=1
  let stroll
  let model,mechanics,frame=0,locked=false,previous=0,generation=0,tween=null,tourClock=0,lights=[]
  let probe=0,period=0,nowRatio=1,quietTimer=0,still=0
  let animating=false,portions,modal=false,hidden=document.hidden
  const requestPack=()=>bundle('song')
  const [kit,cityData,base,sky,maps,palette]=await Promise.all([asset('kit'),bundle('city'),requestPack(initial),hdr(),loadMaps(),json('models/palette.json')])
  gate.progress('布置灯山')
  u.loom.value=maps.loom
  u.fired.value=maps.fired
  u.paintedPaper.value=maps.weaves
  u.brocade.value=maps.kasaya
  const surf=makeSurfaces(palette,maps,u)
  function buildScene(data,id){
    const result=buildParts(data,kit,surf,u,id)
    sectionBuildings(result)
    return result
  }
  const city=buildScene(cityData,'city')
  u.cityField.value=city.irradiance
  scene.environment=sky;scene.environmentIntensity=.074
  const floor=makeFloor(maps,u,1056,640),bg=await atmosphere(sky,u),fireflies=embers(u)
  scene.add(floor,city.group,bg,fireflies)
  const view=()=>state.detail||chapters[state.id].views[state.index]
  const fit=(v)=>{
    const aspect=camera.aspect
    const target=vector(v.look),delta=vector(v.eye).sub(target)
    const narrow=aspect<.98
    const portraitFit=v.portrait??(state.index===0?.73:v.cut?.787:.866)
    const k=Math.max(1,v.width/aspect*(narrow?portraitFit:1))
    const edge=narrow?1.017:1
    const max=103
    // 近处的檐口、前排观众或枝架会遮挡主体，局部机位优先拓宽镜头。
    const grow=Math.min(v.clearance??Infinity,max/delta.length(),Math.pow(k,.674))
    let fov=2*T.MathUtils.radToDeg(Math.atan(Math.tan(T.MathUtils.degToRad(v.fov)/2)*edge*k/grow))
    const eye=target.clone().addScaledVector(delta,grow)
    if(v.follow){
      if(v.follow==='center'&&narrow&&!v.craft){target.x=.24;eye.x-=.323}
      const point=vector(mechanics.track(u.clock.value)[v.follow])
      target.add(point);eye.add(point)
    }
    if(eye.y<1.42)eye.y=Math.min(1.42,v.eye[1])
    if(eye.z>103)eye.z=102.86
    if(eye.z< -33&&v.back)eye.z=-32.5
    if(narrow)target.y-=(v.id?.024:.043)*eye.distanceTo(target)
    return {eye,look:target,fov:Math.min(fov,110)}
  }
  function move(eye,look,fov){
    camera.position.copy(eye)
    controls.target.copy(look)
    camera.fov=fov;camera.updateProjectionMatrix()
    controls.update()
  }
  function resize(snap=false,width=innerWidth,height=innerHeight,renderRatio){
    const w=width,h=height
    const presets={fast:[.83,1130000],auto:[ratio,2540000],fine:[Math.max(1.51,devicePixelRatio),5500000]}
    const [rad,limit]=presets[state.quality]
    const k=renderRatio||Math.min(rad,Math.sqrt(limit/(w*h)))
    const W=Math.floor(w*k),H=Math.floor(h*k)
    nowRatio=k
    u.resolution.value.set(W,H)
    renderer.setSize(W,H,false);fx.resize(W,H)
    camera.aspect=w/h
    // 实时观看固定像素中心。离屏影片和相机快门才会合并多次偏移取样。
    fx.temporal.enabled=locked
    fx.air.enabled=state.quality!=='fast'
    fx.aa.enabled=!locked
    fx.grade.uniforms.sharpness.value=fx.air.enabled?.147:.044
    camera.updateProjectionMatrix()
    if(state.walk)stroll.resize()
    else if(snap&&model)choose(state.index,{instant:true,reset:false,detail:state.detail?.id})
    still=0
  }
  resize()
  window.addEventListener('resize',()=>{if(!locked)resize(true)})
  function rig(id,data){
    const model=buildScene(data,id)
    const mechanics=waterTheatre(model,u)
    mechanics.reflect=reflectingWater(model,u,camera,floor)
    mechanics.releaseWet=refractingWater(mechanics.wet,camera,state,mechanics.jets)
    return {model,mechanics}
  }
  function cutaway(active){
    const strip=active
    city.group.visible=fireflies.visible=floor.visible=bg.visible=!strip
    scene.background=strip?new T.Color(0x12202b):null
    const hemisphere=scene.children.find(o=>o.isHemisphereLight)
    hemisphere.intensity=strip?1.643:.55
    if(state.id==='song'){
      const hidden=/^(CentralTribune|Dragon|Head|Gate|Halo|ImmortalSilk|InnerRoofs|JadePavilion|Mast|Peaks|VotiveLantern|pivot_Paper|pivot_SleeveWind)/
      // 桶内另有随倾角变化的水面，始终隐藏原始的静态占位网格。
      for(const o of model.geo.children)o.visible=o!==model.registry.BucketWater&&!(strip&&hidden.test(o.name))
      for(const o of model.group.children){
        if(o.name==='CandlePoints'||o.name==='GroundContact'||o.isInstancedMesh)o.visible=!strip
      }
    }
    renderer.shadowMap.needsUpdate=true
    scene.fog.density=strip?.0061:.0046
  }
  function forgetMotion(){
    controls.enableDamping=false;controls.update();controls.enableDamping=true
  }
  function choose(index,{instant=false,reset=true,detail=null}={}){
    const chapter=chapters[state.id],old=view()
    if(!chapter.views[index])return false
    if(state.walk){stroll.leave();instant=true}
    state.index=index
    state.detail=detailAt(state.id,index,detail)
    controls.minDistance=state.detail?.craft ? .174 : state.detail ? (state.detail.control==='water' ? .474 : .834) : 1.5
    const v=view()
    controls.maxPolarAngle=Math.PI*(v.id==='sg-ceiling'?.968:.699)
    const trackTime=step()?.at??v.time
    forgetMotion()
    const goal=fit(v)
    const farSide=camera.position.z<-4&&!v.back||camera.position.z>0&&v.back
    const heightChange=Math.abs(camera.position.y-goal.eye.y)
    const jump=!!old?.id||!!v.id||!!v.ev||!!old?.ev||heightChange>23||instant||reduced||locked||!!old?.cut!==!!v.cut||farSide||Math.abs(camera.position.x)>29&&goal.eye.x*camera.position.x<0
    if(!jump&&camera.position.distanceTo(goal.eye)>.035){
      tween={at:0,duration:Math.min(1.89,.684+camera.position.distanceTo(goal.eye)/56),
        start:{eye:camera.position.clone(),look:controls.target.clone(),fov:camera.fov},goal}
    }else{
      tween=null;fx.temporal.reset()
      if(!instant&&!locked&&!reduced)canvas.animate([{opacity:.21},{opacity:1}],{duration:438,easing:'ease-out'})
      move(goal.eye,goal.look,goal.fov)
    }
    if(reset&&trackTime!==undefined)u.clock.value=trackTime-(tween&&state.play?tween.duration*state.speed:0)
    if(u.clock.value<0&&state.id==='song')u.clock.value+=16
    state.time=u.clock.value
    cutaway(!!v.cut)
    fx.air.uniforms.aperture.value=state.quality!=='fast'?(v.focus||0):0
    fx.air.uniforms.focus.value=goal.eye.distanceTo(goal.look)+(v.shift||0)
    if(!locked){
      setHUD(state)
      if(step())document.querySelector('#caption span').textContent=step().caption
    }
    still=0
    if(reset||!step())tourClock=0
    return true
  }
  async function select(id,idx=0,pack=null,detail=null){
    if(!Object.hasOwn(chapters,id))return false
    if(state.walk)stroll.leave()
    const stamp=++generation
    const same=state.id===id&&model
    const wasBusy=state.busy
    state.busy=true
    if(!locked&&!same&&!gallery.has(id))cover(true,id)
    try{
      if(!gallery.has(id)){
        const data=pack||await requestPack(id)
        if(stamp!==generation)return false
        gallery.set(id,rig(id,data))
      }
      if(stamp!==generation)return false
      if(model){
        if(!same)mechanics?.releaseWet?.()
        scene.remove(model.group)
      }
      state.id=id
      controls.minDistance=1.5;controls.maxDistance=187
      state.index=0;state.detail=null;state.reverse=0;state.relight=1;u.direction.value=0;u.phase.value=1.2
      ;({model,mechanics}=gallery.get(id))
      u.field.value=model.irradiance;u.cityField.value=city.irradiance
      lights=model.lights.concat(city.lights)
      scene.add(model.group)
      u.clock.value=0
      choose(chapters[id].views[idx]?idx:0,{instant:true,detail})
      // 新场景首次绘制也要遵循导览的起灯时刻。
      if(step()?.light!==undefined){state.relight=0;state.reverse=step().light}
      if(!locked&&!wasBusy&&!same&&!reduced)canvas.animate([{opacity:.24},{opacity:1}],{duration:600})
      state.busy=false
      draw(.016)
      if(!locked){
        previous=performance.now()
        requestAnimationFrame(()=>{if(!abort&&stamp===generation)cover(false,id)})
      }
      return true
    }catch(e){if(stamp===generation){state.busy=false;fatal(e)}return false}
  }
  function ignite(reverse=state.reverse){
    state.reverse=reverse;state.relight=0
    state.play=true;still=0
    if(!locked)setButtons(state)
    if(sound.active)sound.pluck(392,.086,3.6)
  }
  const note=new T.Vector3()
  const slider=$('progress')
  const label=$('cycleText')
  function display(t,spec){
    const v=view()
    if(v.control){
      const {t}=spec||cycle(u.clock.value)
      const fraction=t/16
      const txt=t<5.9?'绞水提升':t<6.97?'倾水入槽':t<7.98?'注入木柜':t<9.55?'放水成瀑':t<13.07?'停泉落桶':'再启飞泉'
      slider.setAttribute('aria-valuetext',txt)
      if(!animating){
        slider.value=fraction;slider.style.setProperty('--value',(fraction*100)+'%')
      }
      if(label.textContent!==txt)label.textContent=txt
    }
    if(v.notes){
      const pins=$('pins'),coordinates=[]
      for(let [i,[,pos]] of v.notes.entries()){
        const marker=pins.children[i]
        if(!marker)continue
        note.fromArray(pos)
        if(state.id==='song'&&state.index===9&&i>0){
          if(i===2)note.fromArray(model.info.winch.grip)
          note.applyMatrix4(model.registry.BucketFork.matrixWorld)
        }
        if(state.id==='song'&&i===3){
          const jet=model.info.jets[0]
          note.fromArray(jet.tips[2]).sub(vector(jet.pivot)).applyMatrix4(model.registry.Palm_L.matrixWorld)
        }
        const n=note.project(camera)
        const x=(n.x+1)*.5*innerWidth,y=(1-n.y)*.5*innerHeight
        coordinates.push({marker,x,y,dx:v.notes[i][2],dy:v.notes[i][3],depth:n.z})
      }
      placeNotes(coordinates)
    }
  }
  function draw(dt=0){
    if(abort||state.busy||!model)return
    const v=view()
    state.time=u.clock.value
    u.phase.value=-.145+1.29*state.relight
    u.direction.value=state.reverse
    u.power.value=manualPower
    portions=mechanics.update(u.clock.value,!!v.cut,dt)
    mechanics.reflect(state,portions)
    camera.updateMatrixWorld()
    const clip=frusta.prepare(camera,floor,mechanics?.reflect?.sheet)
    city.levels(camera,clip)
    model.levels(camera,clip)
    light(lights,camera,u.clock.value)
    renderer.info.reset()
    if(!locked)renderer.toneMappingExposure=exposureFor(v)
    fx.temporal.begin()
    try{fx.composer.render(dt)}finally{fx.temporal.end()}
    if(!locked&&!state.clean)display(u.clock.value,portions)
    sound.tick(state,portions)
    frame++
  }
  async function guidedView(index){
    if(index>=route.length){
      setTour(false)
      if(!state.clean)message('导览结束。可切换机位，继续观灯。')
      return
    }
    const current=route[index]
    state.guide=index
    state.tour=true;state.play=true
    choose(current.view,{instant:true,detail:current.detail})
    if(current.light!==undefined)ignite(current.light)
    else state.relight=1
    tourClock=0
    setButtons(state)
  }
  function autoMove(dt){
    if(!state.tour||!state.play||tween)return
    const v=view()
    const current=step()
    if(current){
      const {yaw,scale}=gesture(current,tourClock)
      const {eye,look,fov}=fit(current.bucket?{...v,...bucketCamera(u.clock.value)}:v)
      eye.sub(look).applyAxisAngle(new T.Vector3(0,1,0),yaw).multiplyScalar(scale).add(look)
      move(eye,look,fov)
      tourClock+=dt*state.speed
      if(tourClock>=current.seconds)guidedView(state.guide+1).catch(fatal)
      return
    }
    const d=v.back?12:v.cut?11:8.4
    const pc=clamp(tourClock/d)
    const base=fit(v)
    const theta=(1-Math.cos(Math.PI*pc))*.108
    const local=base.eye.sub(base.look)
    local.applyAxisAngle(new T.Vector3(0,1,0),theta)
    local.multiplyScalar(1-.11*blend(pc))
    move(local.add(base.look),base.look,base.fov)
    tourClock+=dt
    if(tourClock>=d){
      const next=state.index+1
      if(next<chapters[state.id].views.length)choose(next)
      else{setTour(false);choose(0)}
    }
  }
  function setTour(on){
    if(step()){
      state.guide=-1
      document.querySelector('#caption span').textContent=view().caption
    }
    state.tour=on
    if(on){
      state.play=true;tourClock=0
      choose(state.index,{reset:false,detail:state.detail?.id})
    }
    setButtons(state);still=0
  }
  function animate(now){
    if(abort)return
    requestAnimationFrame(animate)
    let dt=previous?clamp((now-previous)/1000,0,.11):0
    previous=now
    if(locked||hidden||state.busy||!model||modal||gate.blocked()){probe=0;period=0;return}
    if(state.play){
      u.clock.value+=dt*state.speed*(step()?.rate??1)
      if(state.relight<1)state.relight=Math.min(1,state.relight+dt*state.speed/4.26)
    }
    if(!state.play&&journey.active()){
      const time=journey.advance(u.clock.value,dt)
      if(time!==u.clock.value){u.clock.value=time;still=0}
    }
    if(tween){
      const {start,goal,duration}=tween
      tween.at+=dt
      const p=blend(clamp(tween.at/duration))
      move(start.eye.clone().lerp(goal.eye,p),start.look.clone().lerp(goal.look,p),T.MathUtils.lerp(start.fov,goal.fov,p))
      if(tween.at>=duration)tween=null
      still=0
    }
    autoMove(dt)
    const moved=state.walk?stroll.update(dt):controls.update()
    if(camera.position.y<.474){
      camera.position.y=.474;controls.update()
    }
    if(!moved&&!state.play&&!tween&&++still>1)return
    if(moved)still=0
    draw(dt)
    // 停在固定机位时保持渲染尺寸。只在连续移动时估算下一档分辨率。
    if(state.quality==='auto'&&state.play&&(moved||state.tour||tween)&&dt>.001){
      probe++;period+=dt
      if(probe>65&&period>2.36){
        const fps=probe/period
        const next=clamp(ratio+(fps<25?-.159:fps>55?.084:0),1.03,1.52)
        if(Math.abs(next-ratio)>.03){
          ratio=next
          const capped=Math.min(ratio,Math.sqrt(2540000/(innerWidth*innerHeight)))
          if(Math.abs(nowRatio-capped)>.027)resize()
        }
        probe=0;period=0
      }
    }else{probe=0;period=0}
  }

  function togglePlay(){
    state.play=!state.play;still=0
    setButtons(state)
  }
  function manual(){
    if(state.tour)setTour(false)
    tween=null;still=0
  }
  function inspect(id){
    manual()
    return choose(state.index,{detail:id,reset:!!id})
  }
  function nextView(d){
    manual()
    if(state.detail){
      const list=closeupsFor(state)
      inspect(list[(list.indexOf(state.detail)+list.length+d)%list.length].id)
      return
    }
    const n=chapters[state.id].views.length
    choose((state.index+n+d)%n)
  }
  function hideUI(on){
    detailMenu(false)
    state.clean=on
    document.body.classList.toggle('clean',on)
    $('ui').inert=on
    $('reveal').tabIndex=on?0:-1
    $('prefs').hidden=true
    if(on){stroll?.resetHands();canvas.focus();wake()}
    else{setButtons(state);still=0}
  }
  function wake(){
    if(!state.clean)return
    document.body.classList.remove('quiet')
    clearTimeout(quietTimer);quietTimer=setTimeout(()=>document.body.classList.add('quiet'),2100)
  }
  async function fullscreen(){
    try{
      if(document.fullscreenElement)await document.exitFullscreen()
      else await document.documentElement.requestFullscreen()
    }catch{message('浏览器未允许全屏，可用 H 键隐藏界面。')}
  }
  function photograph(){
    if(abort||state.busy||!model||locked)return
    const a=document.createElement('a')
    a.download='上元灯录-'+chapters[state.id].short+'-'+(state.walk?'步行观灯':view().title)+'.png'
    const w=innerWidth,h=innerHeight
    const gl=renderer.getContext()
    const max=Math.min(3840,renderer.capabilities.maxTextureSize,gl.getParameter(gl.MAX_RENDERBUFFER_SIZE),...gl.getParameter(gl.MAX_VIEWPORT_DIMS))
    const dim=Math.min(max/Math.max(w,h),Math.sqrt(8300000/(w*h)))
    try{
      resize(false,w,h,dim)
      fx.temporal.enabled=fx.air.enabled=true;fx.aa.enabled=false
      fx.temporal.fixedShot=true
      fx.grade.uniforms.sharpness.value=.148
      // 冻结机械时钟和镜头，先在线性空间累积一个像素的 16 个样本，最后一次才显影。
      for(let i=0;i<16;i++){
        fx.air.uniforms.subframe.value=i
        fx.bloom.enabled=fx.grade.enabled=i===15
        draw(0)
      }
      canvas.toBlob(blob=>{
        if(!blob){message('画面保存失败');return}
        a.href=URL.createObjectURL(blob);a.click()
        setTimeout(()=>URL.revokeObjectURL(a.href),8000)
        message('已导出无界面画面')
      },'image/png')
    }catch(err){
      console.warn('画面保存失败',err)
      message('设备无法导出此尺寸的画面。可从展映入口打开图版。')
    }finally{
      fx.temporal.fixedShot=false
      fx.air.uniforms.subframe.value=0
      fx.bloom.enabled=fx.grade.enabled=true
      resize();draw(0)
      previous=performance.now()
    }
  }
  function history(entry){
    if(state.walk)stroll.resetHands()
    modal=true
    if(sound.active)sound.master.gain.setTargetAtTime(.15,sound.ctx.currentTime,.16)
    const focus=state.walk?chapters[state.id].views[stroll.pick()].ref:undefined
    reading(state,entry??focus)
  }
  function exposureFor(v){
    if(state.walk){
      const {x,z,pitch}=state.walk
      const far=blend(clamp((Math.hypot(x,z)-18)/28))
      return .618+.077*far+.252*blend(clamp((-z+1)/16))
    }
    const exposure=.723
    return v.ev??(exposure*(v.gain??1))
  }
  function inspectFrame(s,taps=1){
    if(!s||s.id!==state.id||!chapters[s.id].views[s.view])return false
    state.play=false;tween=null
    if(!locked||state.detail||s.view!==state.index)choose(s.view,{instant:true})
    state.relight=s.phase;state.reverse=s.dir;u.clock.value=s.time
    const v=view()
    const fitView=s.eye?{...v,eye:s.eye,look:s.look,fov:s.fov}:v
    const fitted=fit(fitView)
    move(fitted.eye,fitted.look,fitted.fov)
    fx.air.uniforms.focus.value=controls.target.distanceTo(camera.position)
    fx.temporal.reset();renderer.shadowMap.needsUpdate=true;still=0
    if(!locked)setButtons(state)
    renderer.toneMappingExposure=exposureFor(v)
    for(let j=0;j<taps;j++)draw(0)
    return true
  }
  function seekWater(t){
    u.clock.value=t;still=0;fx.temporal.reset();draw(0)
  }
  function stage(index,time,play){
    manual()
    hideUI(false)
    state.relight=1;state.reverse=0;state.play=play;state.speed=1
    choose(index,{instant:true,reset:false})
    seekWater(time)
    previous=performance.now()
  }
  function leaveToFront(){
    journey.hide()
    if(state.walk)stroll.leave()
    manual();hideUI(false);forgetMotion()
    state.play=false;setButtons(state)
  }
  function enterFromBook(r){
    if(r.mode==='water'){journey.start();return}
    journey.hide()
    manual();hideUI(false)
    state.relight=1;state.reverse=0;state.play=true;state.speed=1
    u.clock.value=0
    choose(r.view,{instant:true,detail:r.detail})
    draw(0)
    previous=performance.now()
  }
  const journey=waterJourney({
    stage,seek:seekWater,read:gate.openBook,
    free:()=>{stage(0,u.clock.value,true);canvas.focus({preventScroll:true})},
    chime:()=>{if(sound.active)sound.pluck(523,.047,1.6)}
  })
  const muteBehindPage=()=>{
    previous=performance.now();still=0
    if(sound.active)sound.master.gain.setTargetAtTime(hidden||gate.blocked()?0:modal?.15:.68,sound.ctx.currentTime,.12)
  }
  stroll=walker(canvas,camera,controls,{
    state,sound,reduced,
    available:()=>!modal&&!locked&&!state.busy&&!!model&&!abort,
    prepare:()=>{manual();choose(0,{instant:true,reset:false});forgetMotion()},
    wake:()=>{still=0},
    reset:()=>{fx.temporal.reset();still=0},
    detail:index=>choose(index,{instant:true,reset:false}),
    exit:()=>{if(!state.walk)return;hideUI(false);manual();choose(0,{instant:true,reset:false})}
  })
  manualDrive(canvas,camera,{
    state,model:()=>model,time:()=>u.clock.value,guided:journey.active,minLift:()=>journey.minLift,
    available:()=>!state.walk&&!gate.blocked()&&!modal&&!locked&&!state.busy&&!!model&&!tween&&!abort,
    begin:()=>{manual();forgetMotion();state.play=false;setButtons(state)},
    seek:t=>journey.active()?journey.seek(t):seekWater(t),
    done:resume=>{state.play=!journey.active()&&resume;still=0;setButtons(state);previous=performance.now()},
    title:i=>typeof i==='object'?i.title:chapters[state.id].views[i].label,
    goto:i=>{if(typeof i==='object')inspect(i.id);else{manual();choose(i)}}
  })
  controls.addEventListener('start',manual)
  controls.addEventListener('change',()=>{still=0})
  canvas.addEventListener('dblclick',()=>{if(state.walk){stroll.home();return}manual();choose(state.index,{reset:false,detail:state.detail?.id})})
  window.addEventListener('pointermove',wake)
  window.addEventListener('pointerdown',e=>{
    wake()
    if(!e.target.closest('#detailBar'))detailMenu(false)
    if(!e.target.closest('#prefs,#gear'))$('prefs').hidden=true
  })
  window.addEventListener('keydown',e=>{
    if(e.ctrlKey||e.altKey||e.metaKey||modal||state.busy||locked||gate.blocked()||e.target.closest?.('#notebook,#archive,#opening'))return
    if(journey.active()){
      if(e.code==='Escape'){e.preventDefault();journey.exit()}
      return
    }
    if(e.target.nodeName==='INPUT'&&['ArrowLeft','ArrowRight','ArrowUp','ArrowDown'].includes(e.code))return
    if(stroll.key(e)){e.preventDefault();return}
    switch(e.code){
      case 'Space':
        if(e.target.nodeName==='BUTTON'&&e.target.matches(':focus-visible')&&e.detail>0)break
        e.preventDefault();togglePlay();break
      case 'ArrowRight':e.preventDefault();nextView(1);break
      case 'ArrowLeft':e.preventDefault();nextView(-1);break
      case 'KeyH':hideUI(!state.clean);break
      case 'KeyR':manual();ignite();break
      case 'KeyF':fullscreen();break
      case 'Escape':
        if(detailMenu(false)){$('detailMenu')?.focus();break}
        if(state.clean){hideUI(false);break}
        if(!$('prefs').hidden){$('prefs').hidden=true;break}
        if(state.detail)inspect(null)
        if(state.tour)setTour(false)
        break
      case 'Home':manual();choose(0);break
      case 'Digit1':manual();choose(0);break
    }
  })
  $('logo').onclick=()=>{manual();select('song')}
  $('ui').addEventListener('click',e=>{
    const b=e.target.closest('button')
    if(!b||locked)return
    if('view' in b.dataset){manual();choose(+b.dataset.view)}
    if(b.id==='detailMenu')detailMenu('toggle')
    if('detail' in b.dataset||'step' in b.dataset){
      const keyboard=document.activeElement===b&&e.detail===0
      if('detail' in b.dataset)inspect(b.dataset.detail)
      else nextView(Number(b.dataset.step))
      if(keyboard)($('detailMenu')||$('lookCloser'))?.focus()
    }
    if(b.dataset.quality){
      state.quality=b.dataset.quality
      ratio=innerWidth<700?1.44:1.31
      setButtons(state);resize()
      fx.air.uniforms.aperture.value=state.quality!=='fast'?(view().focus||0):0
    }
  })
  $('archive').addEventListener('close',()=>{
    modal=false;still=0;previous=performance.now()
    muteBehindPage()
  })
  $('archive').onclick=e=>{if(e.target===$('archive')&&e.clientX<$('archive').getBoundingClientRect().left)$('archive').close()}
  $('closeBook').onclick=()=>$('archive').close()
  $('caption').onclick=$('history').onclick=()=>history()
  $('snap').onclick=photograph
  $('storyTrail').onclick=()=>{
    if(state.walk)stroll.resetHands()
    $('prefs').hidden=true
    gate.resume()
  }
  $('storyAgain').onclick=gate.reopen
  $('seekWater').onclick=()=>gate.request({mode:'water',view:1})
  $('gear').onclick=()=>{$('prefs').hidden=!$('prefs').hidden}
  $('closeGear').onclick=()=>{$('prefs').hidden=true}
  $('clean').onclick=()=>hideUI(true)
  $('reveal').onclick=()=>hideUI(false)
  $('recenter').onclick=()=>{if(state.walk){stroll.home();return}manual();choose(state.index,{reset:false,detail:state.detail?.id})}
  $('homeCam').onclick=()=>{manual();choose(0);$('prefs').hidden=true}
  $('guideAll').onclick=()=>{
    $('prefs').hidden=true
    manual();state.speed=1
    guidedView(0).catch(fatal)
  }
  $('walkPlay').onclick=$('play').onclick=togglePlay
  $('againWater').onclick=()=>{
    manual();state.speed=.25
    u.clock.value=state.index===8?2.747:state.index===9?1.364:1.889
    state.play=true;previous=performance.now();fx.temporal.reset()
    renderer.shadowMap.needsUpdate=true
    setButtons(state);draw(0)
  }
  $('tour').onclick=()=>setTour(!state.tour)
  $('relight').onclick=()=>{manual();ignite();if(view().cut&&state.id==='song')choose(0)}
  $('fullscreen').onclick=fullscreen
  document.addEventListener('fullscreenchange',()=>setButtons(state))
  document.addEventListener('visibilitychange',()=>{
    hidden=document.hidden;previous=performance.now();still=0;fx.temporal.reset()
    muteBehindPage()
  })
  $('pace').onclick=()=>{
    const choices=[1,.5,.25,1.5]
    state.speed=choices[(choices.indexOf(state.speed)+1)%choices.length]
    setButtons(state)
  }
  $('audio').onclick=async()=>{
    try{await sound.switch(!state.sound);state.sound=!state.sound;setButtons(state)}
    catch{message('当前环境无法启用音景。')}
  }
  $('light').oninput=e=>{
    const v=Number(e.target.value)
    manualPower=v/100;u.power.value=manualPower
    $('lightValue').textContent=v+'%'
    e.target.style.setProperty('--value',((v-10)/135*100)+'%')
    still=0
  }
  $('light').oninput({target:$('light')})
  slider.onpointerdown=()=>{animating=true}
  slider.onpointerup=slider.onpointercancel=slider.onblur=()=>{animating=false}
  slider.oninput=()=>{
    manual()
    const a=parseFloat(slider.value)
    u.clock.value=(a*15.99999+12)%16
    state.play=false;still=0;setButtons(state);fx.temporal.reset()
    slider.style.setProperty('--value',a*100+'%')
    draw(.55)
  }
  window.art={stroll,renderer,scene,camera,fx,u,controls,city,sky,floor,resize,state,select,choose,draw,view,move,fit,ignite,inspectFrame,
    get model(){return model},get mechanics(){return mechanics},get mounted(){return [...gallery.keys()]},
    debug(){return [frame,JSON.stringify(renderer.info.render),camera.position.toArray(),controls.target.toArray(),window.faults?.slice(0,2),state.id,state.index,nowRatio]},
    lock(w=1920,h=1080,s=1){
      if(state.walk)stroll.leave()
      manual();locked=true;state.quality='fine';state.play=false
      controls.enabled=false;forgetMotion();resize(false,w,h,s)
    },
    paint({eye,look,fov,time,phase=1,exposure=.743,direction=0,aperture=0,focus,dt=1/24}){
      if(!locked)throw new Error('请先锁定输出尺寸')
      move(vector(eye),vector(look),fov)
      state.relight=phase;state.reverse=direction
      u.clock.value=time
      fx.air.uniforms.aperture.value=aperture
      fx.air.uniforms.focus.value=focus??camera.position.distanceTo(controls.target)
      renderer.toneMappingExposure=exposure
      draw(dt)
    },
    release(){
      locked=false;state.play=true;controls.enabled=true;state.quality='auto';resize()
      renderer.toneMappingExposure=.743
      choose(0,{instant:true});cover(false,state.id)
    }}
  gate.progress('绘制首帧')
  if(!await select(initial,routeIn.view,base,routeIn.detail)||abort)return
  if(routeIn.mode==='water')journey.start()
  else if(params.get('tour')==='all')await guidedView(0)
  else if(params.has('pair'))inspectFrame(atPair(params.get('pair'),Number(params.get('frame')),Number(params.get('side'))))
  else if(params.has('entry')&&chapters[state.id].entries[Number(params.get('entry'))]){
    history(Number(params.get('entry')))
  }
  else if(params.has('walk'))stroll.enter(Number(params.get('walk')))
  if(params.has('clean')&&!modal&&!journey.active())hideUI(true)
  $('reveal').tabIndex=state.clean?0:-1
  requestAnimationFrame(()=>{
    if(abort)return
    gate.enter({leave:leaveToFront,enter:enterFromBook,pause:muteBehindPage})
    animate(performance.now())
  })
}
start().catch(fatal)
