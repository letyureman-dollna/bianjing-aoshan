import {gpu,software,clamp,radians,wrap,viewBasis,at} from './roam-project.js'
const $=id=>document.getElementById(id)
const field=$('field'),box=$('info'),screen=$('sphere'),room=$('room')
const seats=JSON.parse($('seats').textContent)
const tabs=[...document.querySelectorAll('[data-stop]')]
const buttons=[...document.querySelectorAll('[data-pose]')]
const refs=[...document.querySelectorAll('#refs>div')]
const reduce=matchMedia('(prefers-reduced-motion: reduce)').matches
let engine,canvas=screen
let w=1,h=1,off=0,ready=false,level=0,version=0
let index=0,chosen=0,manual=false
let yaw=0,pitch=0,fov=60,turn=null,prev=0,auto=false,handle=0,notify=0
const pointers=new Map()
const mediaFile=(name,mime='image/jpeg')=>{
  const value=$(name).textContent
  if(typeof Uint8Array.fromBase64==='function')return new Blob([Uint8Array.fromBase64(value)],{type:mime})
  const parts=[]
  for(let a=0;a<value.length;a+=131072){
    const chunk=atob(value.slice(a,a+131072)),bytes=new Uint8Array(chunk.length)
    for(let n=0;n<chunk.length;n++)bytes[n]=chunk.charCodeAt(n)
    parts.push(bytes)
  }
  return new Blob(parts,{type:mime})
}
function toast(message,life=2560){
  const label=$('message')
  clearTimeout(notify);label.textContent=message;label.hidden=false
  if(life)notify=setTimeout(()=>label.hidden=true,life)
}
function render(){
  if(!ready)return
  const basis=viewBasis(yaw,pitch,fov,w/h,off)
  engine.draw(basis)
  room.dataset.angles=[yaw,pitch,fov,off].map(v=>v.toFixed(3)).join(',')
  const text=`${level.toLocaleString('en-US')} px　·　${Math.round(fov)}°`
  if($('readout').textContent!==text)$('readout').textContent=text
}
function animate(now){
  handle=0
  if(turn){
    const t=clamp((now-turn.t)/turn.d,0,1)
    const v=t*t*(3-2*t)
    yaw=wrap(turn.x+turn.dx*v)
    pitch=turn.y+turn.dy*v
    fov=turn.z+turn.dz*v
    if(t===1)turn=null
  }
  if(auto&&ready&&prev&&!document.hidden)yaw=wrap(yaw+Math.min(now-prev,95)*.0069)
  prev=now
  render()
  if(auto||turn)kick()
}
function kick(){
  if(!handle)handle=requestAnimationFrame(animate)
}
function spin(on){
  auto=on;prev=0
  $('rotate').setAttribute('aria-pressed',String(on))
  $('rotate').title=on?'停止环视（空格）':'自动环视（空格）'
  if(on){
    seize(true)
    kick()
  }
}
function seize(keep=false){
  if(!keep&&auto)spin(false)
  turn=null
  if(!manual){
    manual=true
    buttons.forEach(b=>b.setAttribute('aria-pressed','false'))
  }
}
function preset(m){
  const [,x,y,v]=seats[index].poses[m],aspect=w/h
  const clean=document.body.classList.contains('clean')
  const adjust=clean?1:(h>480?1.076:1.025)
  let scale=adjust*Math.max(1,Math.pow(1.53/aspect,.48))
  if(aspect>2.22)scale*=Math.pow(2.22/aspect,.51)
  const aim=2*Math.atan(Math.tan(v*radians/2)*scale)/radians
  return [x,y,clamp(aim,12,aspect<1?105:92)]
}
function size(){
  const a=field.getBoundingClientRect()
  const oldw=w,oldh=h
  w=Math.max(2,a.width);h=Math.max(2,a.height)
  off=document.body.classList.contains('clean')?0:clamp((h<520?20:innerWidth<681?104:67)/h,0,.216)
  engine.resize(w,h,window.devicePixelRatio||1)
  if(!manual&&!turn&&(w!==oldw||h!==oldh))fov=preset(chosen)[2]
  kick()
}
function face(m,instant=false){
  spin(false);manual=false;chosen=m
  const row=seats[index].poses[m],key='link-'+index+'-'+m
  refs.forEach(el=>el.hidden=el.id!==key)
  $('copy').textContent=row[6]
  buttons.forEach((b,i)=>b.setAttribute('aria-pressed',String(i===m)))
  const [x,y,z]=preset(m)
  if(instant||reduce||!ready){
    turn=null;yaw=x;pitch=y;fov=z
  }else{
    const a=wrap(x-yaw)
    turn={x:yaw,y:pitch,z:fov,dx:a,dy:y-pitch,dz:z-fov,t:performance.now(),d:clamp(460+Math.abs(a)*5,460,1290)}
  }
  kick()
}
async function decode(data,width){
  if(typeof createImageBitmap==='function'){
    try{return await createImageBitmap(data,{resizeWidth:width,resizeHeight:width/2,resizeQuality:'high',imageOrientation:'none',premultiplyAlpha:'none',colorSpaceConversion:'none'})}catch{}
  }
  const url=URL.createObjectURL(data)
  try{
    const image=new Image()
    image.src=url
    await image.decode()
    if(image.naturalWidth===width)return image
    const cn=document.createElement('canvas');cn.width=width;cn.height=width/2
    cn.getContext('2d').drawImage(image,0,0,width,width/2)
    return cn
  }finally{URL.revokeObjectURL(url)}
}
async function loadAt(token,s,tag,res){
  if(token!==version)return
  const asset=mediaFile(tag+'-'+s.id)
  const im=await decode(asset,res)
  try{
    if(token!==version)return
    if(!im.width||im.width!==res||im.height!==res/2)throw new Error('球面图像尺寸异常')
    engine.upload(im)
    level=res;ready=true;render()
    canvas.style.opacity='1'
    room.dataset.loaded=String(res)
  }finally{im.close?.()}
}
function changeHash(id){
  if(location.hash!=='#'+id){
    try{history.replaceState(null,'','#'+id)}catch{}
  }
}
async function visit(i,p=0){
  if(i<0||i>=seats.length)i=0
  index=i;spin(false);turn=null;pointers.clear()
  const s=seats[index],token=++version
  const requested=Number.isInteger(p)&&s.poses[p]?p:0
  changeHash(s.id)
  room.dataset.stop=s.id;room.setAttribute('aria-busy','true');room.dataset.loaded='0'
  ready=false;level=0;engine.clear()
  canvas.style.opacity='0'
  $('background').style.backgroundImage='url("data:image/jpeg;base64,'+$('poster-'+s.id).textContent+'")'
  tabs.forEach((b,n)=>b.setAttribute('aria-current',n===index?'location':'false'))
  buttons.forEach((b,j)=>b.textContent=s.poses[j][0])
  $('name').textContent=s.name
  $('at').textContent='0'+(index+1)+'　／　'+s.era+' · '+s.place+'　静帧'
  document.title=s.name+' · 灯下环游'
  $('readout').textContent='正在展开'
  $('message').hidden=true
  face(requested,true)
  let loaded=false
  const mobile=matchMedia('(pointer: coarse)').matches||Math.min(innerWidth,innerHeight)<600
  const max=engine.kind==='webgl2'?Math.min(engine.max,mobile?6144:s.w):engine.max
  const low=Math.min(s.low,max)
  try{
    await loadAt(token,s,'small',low)
    if(token!==version)return
    loaded=true
    if(max>low&&s.w>low){
      await new Promise(done=>requestAnimationFrame(()=>done()))
      if(token!==version)return
      const large=Math.min(s.w,max)
      try{await loadAt(token,s,'large',large)}
      catch(error){
        if(token!==version)return
        if(large>6144)await loadAt(token,s,'large',6144)
        else throw error
      }
    }
  }catch(error){
    if(token!==version)return
    if(!loaded&&engine.kind==='webgl2'){
      fallback()
      return visit(i,p)
    }
    if(!loaded){
      $('readout').textContent='平面预览'
      toast('当前设备无法展开全景，可保存全景原图。',6500)
    }else toast('已按当前设备可用的分辨率显示。')
  }finally{
    if(token===version){
      room.setAttribute('aria-busy','false')
      room.dataset.mode=engine.kind
    }
  }
}
function zoom(factor,x=0,y=off){
  seize()
  const before=at(viewBasis(yaw,pitch,fov,w/h,off),x,y)
  fov=clamp(2*Math.atan(Math.tan(fov*radians/2)*factor)/radians,11,108)
  // 缩放时把鼠标指向的物件留在原处。
  for(let j=0;j<4;j++){
    const after=at(viewBasis(yaw,pitch,fov,w/h,off),x,y)
    yaw=wrap(yaw+wrap(before[0]-after[0]));pitch=clamp(pitch+before[1]-after[1],-89.98,89.98)
  }
  kick()
}
function finger(a){
  const box=field.getBoundingClientRect()
  return [2*(a.clientX-box.left)/w-1,1-2*(a.clientY-box.top)/h]
}
function center(){
  const points=[...pointers.values()]
  if(points.length<2)return points[0]
  const [[x,y],[a,b]]=points
  return [(x+a)/2,(y+b)/2,Math.max(.009,Math.hypot((x-a)*w/h,y-b))]
}
function bindPointer(target){
  let lastTap
  target.onpointerdown=e=>{
    if(e.button!==0||pointers.size>=2)return
    e.preventDefault();seize()
    target.setPointerCapture(e.pointerId)
    pointers.set(e.pointerId,finger(e))
    if(e.pointerType==='touch'&&pointers.size===1){
      const now=performance.now()
      if(lastTap&&now-lastTap.t<318&&Math.hypot(lastTap.x-e.clientX,lastTap.y-e.clientY)<13){
        face(0);lastTap=null
      }else lastTap={t:now,x:e.clientX,y:e.clientY}
    }
  }
  target.onpointermove=e=>{
    if(!pointers.has(e.pointerId))return
    const old=center();pointers.set(e.pointerId,finger(e))
    const mid=center()
    if(old.length===3)zoom(old[2]/mid[2],old[0],old[1])
    const factor=Math.tan(fov*radians/2)/radians
    yaw=wrap(yaw-(mid[0]-old[0])*w/h*factor)
    pitch=clamp(pitch-(mid[1]-old[1])*factor,-89.98,89.98)
    kick()
  }
  target.onpointerup=target.onpointercancel=target.onlostpointercapture=e=>pointers.delete(e.pointerId)
  target.ondblclick=()=>face(0)
  target.addEventListener('wheel',e=>{
    e.preventDefault()
    zoom(Math.exp(clamp(e.deltaY*(e.deltaMode===1?.035:e.deltaMode===2?.52:.00136),-.56,.56)),...finger(e))
  },{passive:false})
}
function fallback(){
  try{engine?.close()}catch{}
  const next=document.createElement('canvas')
  next.id='sphere';next.tabIndex=0;next.setAttribute('aria-label',canvas.getAttribute('aria-label'))
  canvas.replaceWith(next);canvas=next
  engine=software(canvas)
  bindPointer(canvas);size()
}
function hide(){
  $('show').hidden=!document.body.classList.toggle('clean')
  size()
}
async function expand(){
  try{
    if(document.fullscreenElement)await document.exitFullscreen()
    else await document.documentElement.requestFullscreen()
  }catch{toast('当前浏览器不支持页面全屏，可按 H 隐藏控件。')}
}
function save(blob,name){
  if(!blob)return toast('保存失败，请重试。')
  const a=document.createElement('a')
  const url=URL.createObjectURL(blob)
  a.href=url;a.download=name;document.body.append(a);a.click();a.remove()
  setTimeout(()=>URL.revokeObjectURL(url),45000)
}
function photo(){
  if(!ready)return toast('全景正在展开。')
  const name='上元灯录-'+seats[index].name+'-取景.png'
  render()
  canvas.toBlob(b=>save(b,name),'image/png')
}
$('download').onclick=()=>{
  const s=seats[index]
  save(mediaFile('large-'+s.id),'上元灯录-'+s.name+'-360.jpg')
}
$('photo').onclick=photo;$('help').onclick=()=>{spin(false);box.showModal()}
$('close').onclick=e=>{e.preventDefault();box.close()}
$('rotate').onclick=()=>spin(!auto)
$('eye').onclick=$('show').onclick=hide
$('expand').onclick=expand;$('reset').onclick=()=>face(0)
$('zoom').onclick=()=>zoom(.777)
$('out').onclick=()=>zoom(1/.777)
buttons.forEach((b,j)=>b.onclick=()=>face(j))
tabs.forEach((b,i)=>b.onclick=e=>{
  e.preventDefault()
  if(i===index&&ready)face(0)
  else visit(i)
})
function fromAddress(){
  const i=seats.findIndex(s=>s.id===location.hash.slice(1))
  visit(i,Number(new URLSearchParams(location.search).get('focus')||0))
}
window.addEventListener('hashchange',fromAddress)
window.addEventListener('resize',size)
if('ResizeObserver' in window)new ResizeObserver(size).observe(field)
document.addEventListener('fullscreenchange',()=>{
  $('expand').setAttribute('aria-label',document.fullscreenElement?'退出全屏':'全屏')
  size()
})
document.addEventListener('visibilitychange',()=>{prev=0})
window.addEventListener('keydown',e=>{
  if(box.open||e.altKey||e.ctrlKey||e.metaKey)return
  const key=e.key.toLowerCase()
  if(key===' '&&['BUTTON','A'].includes(e.target.tagName))return
  if(e.repeat&&!['arrowright','arrowleft','arrowdown','arrowup','-','+','='].includes(key))return
  const step=(e.shiftKey?15:4.1)*Math.sqrt(fov/55)
  if(['arrowright','arrowleft','arrowdown','arrowup'].includes(key)){
    seize()
    yaw=wrap(yaw+({'arrowright':step,'arrowleft':-step}[key]||0))
    pitch=clamp(pitch+({'arrowup':step,'arrowdown':-step}[key]||0),-89.98,89.98);kick()
  }else if(/^[1-9]$/.test(key)&&+key<=seats.length)visit(+key-1)
  else if(key==='home')face(0)
  else if(key==='+'||key==='=')zoom(.833)
  else if(key==='-'||key==='_')zoom(1/.833)
  else if(key==='h')hide()
  else if(key==='escape'&&document.body.classList.contains('clean'))hide()
  else if(key===' ')spin(!auto)
  else if(key==='f')expand()
  else if(key==='s')photo()
  else if(key==='?')$('help').click()
  else return
  e.preventDefault()
})
try{
  const context=canvas.getContext('webgl2',{alpha:false,antialias:false,preserveDrawingBuffer:true,powerPreference:'low-power'})
  if(!context)throw new Error('WebGL 2 未启用')
  engine=gpu(canvas,context)
  bindPointer(canvas);size()
  screen.addEventListener('webglcontextlost',e=>{
    e.preventDefault()
    if(engine.kind!=='webgl2')return
    fallback();visit(index,chosen)
  })
}catch{fallback()}
fromAddress()
