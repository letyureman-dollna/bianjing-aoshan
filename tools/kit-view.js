import * as T from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {OrbitControls} from 'three/addons/controls/OrbitControls.js'
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js'
import record from '../content/research/汴京鳌山考据.json' with {type:'json'}

const $=s=>document.getElementById(s)
const canvas=document.querySelector('canvas'),source=$('space')
const cache={},raw={}
let showing='white',root,renderer,camera,controls,frame,scene,model,choice,clock=0,play=false,then=0,revision=0
const idOf=k=>k==='white'?'Aoshan-White':'Aoshan-Hoist'
const abbreviations={
  white:[
    ['All','全貌','name','灯山白模','保留三门、楼阁、双龙、造像、长竿与山后机关。选一个部件组，单独旋转查看。'],
    ['GatesAndRoof','三门楼阁','signs'],['DragonLeft','左龙','dragons'],['DragonRight','右龙','dragons'],
    ['LionAndRider','文殊青狮','fingers'],['ElephantAndRider','普贤白象','figures'],
    ['PaperTheatre','竿头百戏','paper','竿头百戏','长竿上共悬 16 身纸人。独立白模省去御街两廊，另补两副细架承接灯绳，节点名以 SideRig 开头。'],
    ['Hoist','山后水工','lift'],['Lanterns','灯笼','colour','架上灯笼','每一盏灯都能单独选取。多盏共用灯体网格，方便批量替换样式。'],
    ['Street','御街围界','paper','御街围界','两段围界标示百戏区域。模型缩短了街道，也简化了围界的范围和做法。']
  ],
  hoist:[
    ['All','工作台','lift','辘轳与悬桶','转动轮轴，绳索便把木桶带到高处。拖动时间条，在第 6 至 7 秒之间细看翻桶动作。'],
    ['Full','全架','lift','提水架全貌','提水架与高处的木柜分处两侧。木桶沿立柱之间升降，下方为取水处。'],
    ['Windlass','辘轳','lift'],['BucketFork','翻桶拨叉','fork'],['Bucket','悬桶','fork','悬桶','留意桶侧突出的短轴。桶抵达支座后，拨销带动桶身转动。'],
    ['HoistBearings','支座','fork','支座','支座承接桶侧短轴，让提水与倾水两段动作衔接。'],
    ['Skeleton','木柜与架','reservoir','木柜与支架','水槽把水引向高处的木柜。完整网页还演示了水流经过导槽、进入木柜的过程。']
  ]
}
const loader=new GLTFLoader()
function fail(error){
  $('problem').hidden=false
  $('problem').textContent='无法打开预览。请用支持 WebGL 2 的浏览器，或将同目录中的 GLB 导入 Blender。'+error.message
}
async function load(k){
  if(cache[k])return cache[k]
  const encoded=$(idOf(k)).textContent
  const gz=Uint8Array.fromBase64?Uint8Array.fromBase64(encoded):Uint8Array.from(atob(encoded),c=>c.charCodeAt(0))
  const bin=await new Response(new Blob([gz]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()
  raw[k]=bin
  const gltf=await loader.parseAsync(bin,'')
  const {scene,animations}=gltf
  let mixer,action
  if(animations.length){
    mixer=new T.AnimationMixer(scene)
    action=mixer.clipAction(animations[0])
    action.setLoop(T.LoopOnce,1).play().clampWhenFinished=true
  }
  let tris=0
  scene.traverse(o=>{if(o.isMesh){o.castShadow=o.receiveShadow=true;tris+=o.geometry.index.count/3}})
  return cache[k]={root:scene,mixer,action,tris}
}
function fit(){
  if(!choice)return
  const key=choice[0],white=showing==='white'
  const box=new T.Box3().setFromObject(choice.object,true)
  if(!white&&key==='All')box.set(new T.Vector3(-4.5,20,-3),new T.Vector3(4.5,27,2.6))
  const center=box.getCenter(new T.Vector3())
  if(white&&key==='All')center.set(0,18,2)
  const direction=white?new T.Vector3(.34,.25,1):new T.Vector3(.48,.34,-1)
  if(key==='Hoist')direction.set(.31,.22,-1)
  if(key==='Windlass'||key==='BucketFork')direction.set(1,.37,-.52)
  if(key==='Street')direction.set(.16,1,.56)
  if(!white&&key==='All')direction.set(.52,.29,-1)
  const s=box.getSize(new T.Vector3())
  const slope=Math.tan(camera.fov*Math.PI/360)
  const a=camera.aspect
  const distance=white&&key==='All'?Math.max(24,38/a)/slope+8:
    1.12*Math.max((s.y+s.z*.26)/2,(s.x+s.z*.36)/2/a)/slope+Math.max(s.x,s.z)*.55
  const framing=(!white&&key==='All')?.83:1
  controls.minDistance=Math.max(.06,distance/90)
  controls.maxDistance=Math.max(30,distance*5)
  controls.target.copy(center)
  camera.position.copy(direction.normalize().multiplyScalar(distance*framing)).add(center)
  camera.near=Math.max(.008,distance*.00032)
  camera.far=Math.max(1000,distance*10)
  camera.updateProjectionMatrix();controls.update();redraw()
}
function select(key){
  const list=abbreviations[showing]
  const item=list.find(x=>x[0]===key)||list[0]
  const [part,name,ref,title,explain]=item
  const n=record.notes.find(n=>n.id===ref),q=n.evidence[0],s=record.sources[q.source]
  const object=part==='All'||part==='Full'?root:root.getObjectByName(part)
  if(!object)throw Error(part)
  choice={...item,object}
  root.traverse(o=>{o.visible=true})
  if(object!==root){
    for(let current=object;current!==root;current=current.parent){
      for(const other of current.parent.children)other.visible=other===current
    }
  }
  for(const b of $('parts').children)b.setAttribute('aria-pressed',String(b.dataset.id===part))
  $('title').textContent=title||n.topic
  $('explain').textContent=explain||n.reading
  $('quote').textContent=q.text
  $('source').href=s.url
  $('source').textContent=s.title+' · '+q.section+' ↗'
  $('limits').textContent=n.boundary
  $('tag').textContent=name+'　/　'+(part==='All'||part==='Full'?idOf(showing):part)
  $('playback').hidden=!model.mixer||object!==root
  if(model.mixer){
    setPlay(false)
    seek(part==='Full'?3.57:part==='All'?6.38:5.87)
  }
  fit()
}
async function choose(k){
  const current=++revision
  setPlay(false)
  $('download').disabled=true
  const selected=await load(k)
  if(current!==revision)return
  $('white').setAttribute('aria-pressed',String(k==='white'))
  $('hoist').setAttribute('aria-pressed',String(k==='hoist'))
  if(root)scene.remove(root)
  showing=k;model=selected;root=selected.root;scene.add(root)
  $('download').disabled=false
  $('label').textContent=k==='white'?'灯山白模':'提水机关'
  $('statistics').textContent='GLB　/　'+(raw[k].byteLength/1048576).toFixed(1)+' MiB　/　'+model.tris.toLocaleString('en-US')+' 三角面　/　Y 轴向上'
  $('counts').textContent=k==='white'?'9 组 · 824 个网格节点 · 无贴图':'28 个网格节点 · 16 秒循环 · 机械动作'
  $('parts').innerHTML=abbreviations[k].map(([id,label])=>`<button data-id="${id}">${label}</button>`).join('')
  select('All')
  document.body.dataset.model=k
}
function setPlay(active){
  play=active;then=0;$('play').textContent=play?'暂停':'播放'
  if(play)redraw()
}
function seek(time){
  clock=time
  model.action.paused=false;model.action.enabled=true
  model.mixer.setTime(time)
  $('time').value=time;$('readout').textContent=time.toFixed(2)+' s'
  if(!play)redraw()
}
function redraw(){
  if(!frame)frame=requestAnimationFrame(render)
}
function render(now){
  frame=0
  if(play&&model?.mixer){
    if(then)seek((clock+Math.min(.1,(now-then)*.001))%16)
    then=now;redraw()
  }
  if(scene&&root)renderer.render(scene,camera)
}
function init(){
  scene=new T.Scene()
  renderer=new T.WebGLRenderer({canvas,alpha:true,antialias:true,powerPreference:'high-performance',preserveDrawingBuffer:true})
  renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFShadowMap
  renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=.91
  const pmrem=new T.PMREMGenerator(renderer)
  const room=new RoomEnvironment()
  scene.environment=pmrem.fromScene(room,.04).texture
  scene.environmentIntensity=.19;room.dispose();pmrem.dispose()
  const key=new T.DirectionalLight(0xffe8c9,2.3);key.position.set(-49,83,45)
  key.target.position.set(0,15,2);key.castShadow=true
  key.shadow.mapSize.setScalar(2048)
  key.shadow.bias=-.00017;key.shadow.normalBias=.024;key.shadow.radius=1.2
  Object.assign(key.shadow.camera,{left:-46,right:46,top:46,bottom:-46,near:.2,far:170})
  key.shadow.camera.updateProjectionMatrix()
  scene.add(key.target)
  const back=new T.DirectionalLight(0xffc985,1.09);back.position.set(2,4,-6)
  scene.add(key,back,new T.HemisphereLight(0xc9deff,0x644732,.52))
  camera=new T.PerspectiveCamera(35,1,.05,1200)
  controls=new OrbitControls(camera,canvas)
  controls.addEventListener('change',redraw)
  const resize=()=>{
    const w=source.clientWidth,h=source.clientHeight
    if(!w||!h)return
    renderer.setPixelRatio(Math.min(2,devicePixelRatio,Math.sqrt(2700000/(w*h))))
    renderer.setSize(w,h,false)
    camera.aspect=w/h;camera.updateProjectionMatrix()
    fit()
  }
  new ResizeObserver(resize).observe(source);resize()
  $('white').onclick=()=>choose('white').catch(fail)
  $('hoist').onclick=()=>choose('hoist').catch(fail)
  $('parts').onclick=e=>{if(e.target.dataset.id)select(e.target.dataset.id)}
  $('reset').onclick=fit
  $('play').onclick=()=>setPlay(!play)
  $('time').oninput=e=>{setPlay(false);seek(+e.target.value)}
  document.addEventListener('keydown',e=>{
    if(e.target.tagName==='INPUT'||e.metaKey||e.ctrlKey)return
    if(e.code==='Home'){e.preventDefault();fit()}
  })
  $('download').onclick=()=>{
    const a=document.createElement('a')
    a.download=idOf(showing)+'.glb'
    a.href=URL.createObjectURL(new Blob([raw[showing]],{type:'model/gltf-binary'}))
    a.click();setTimeout(()=>URL.revokeObjectURL(a.href),5000)
  }
  choose(location.hash==='#hoist'?'hoist':'white').catch(fail)
}
try{init()}catch(e){fail(e)}
