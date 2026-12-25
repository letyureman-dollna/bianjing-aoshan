// 非浏览器的 Node.js 离屏检查。LinkeDOM 负责控件，ANGLE 在本机执行 Three.js 着色器。
// 不读取登录信息，不连接外部网页。运行前单独安装 data/qa/native 所列的测试依赖。
import * as T from 'three'
import {HDRLoader} from 'three/addons/loaders/HDRLoader.js'
import {parseHTML} from 'linkedom'
import {runInThisContext} from 'node:vm'
import {createHash} from 'node:crypto'
import {resolveObjectURL} from 'node:buffer'
import {readFile,writeFile,mkdir} from 'node:fs/promises'
import {readFileSync} from 'node:fs'
import {createRequire} from 'node:module'
import {fileURLToPath} from 'node:url'
import {strict as assert} from 'node:assert'
import {execFileSync} from 'node:child_process'
import {chapters} from '../src/chapters.js'
import {route,tourDuration} from '../src/tour.js'
process.chdir(fileURLToPath(new URL('../',import.meta.url)))
const local=createRequire(new URL('../data/qa/native/package.json',import.meta.url))
const {createWebGLRenderingContext}=local('node-gles-webgl2')
const {loadImage,Path2D,createCanvas}=local('@napi-rs/canvas')
const options=new URLSearchParams(process.argv[2]||'scene=song')
const out='data/qa/validation/'+(options.get('folder')||'gpu')
await mkdir(out,{recursive:true})
const embedded=options.has('embedded')
const file=embedded?'delivery/上元灯录.html':'index.html'
const markup=await readFile(file,'utf8')
const {document,window}=parseHTML(markup)
const $=s=>document.querySelector(s)
const W=+(options.get('w')||960),H=+(options.get('h')||540)
const dom=$('#view')
const margin=options.has('film')||options.has('pairs')?1:1.58
const testPhoto=options.has('photograph')
const widthGL=testPhoto?Math.max(Math.ceil(W*margin),Math.ceil(3840*W/Math.max(W,H))):Math.ceil(W*margin)
const heightGL=testPhoto?Math.max(Math.ceil(H*margin),Math.ceil(3840*H/Math.max(W,H))):Math.ceil(H*margin)
const context=createWebGLRenderingContext({width:widthGL,height:heightGL,majorVersion:3,minorVersion:0,webGLCompatibility:true})
const gl=new Proxy({canvas:dom},{get(target,key){
  if(Object.hasOwn(target,key))return target[key]
  const value=context[key]
  if(typeof value!=='function')return value
  // ANGLE 会立刻复用删除后的数字句柄。与浏览器相同，每张新纹理都应有独立的对象标识。
  if(key==='framebufferTexture2D')return target[key]=(a,b,t,tex,l)=>context.framebufferTexture2D(a,b,t,tex?.texture??tex,l)
  if(key==='framebufferTextureLayer')return target[key]=(a,b,tex,l,z)=>context.framebufferTextureLayer(a,b,tex?.texture??tex,l,z)
  if(key==='createTexture')return target[key]=()=>({texture:context.createTexture()})
  if(key==='bindTexture')return target[key]=(mode,tex)=>context.bindTexture(mode,tex?.texture??tex)
  if(key==='deleteTexture'||key==='isTexture')return target[key]=tex=>value.call(context,tex?.texture??tex)
  if(key==='createFramebuffer')return target[key]=()=>({framebuffer:context.createFramebuffer()})
  if(key==='bindFramebuffer')return target[key]=(mode,fb)=>context.bindFramebuffer(mode,fb?.framebuffer??fb)
  if(key==='deleteFramebuffer'||key==='isFramebuffer')return target[key]=fb=>value.call(context,fb?.framebuffer??fb)
  return target[key]=value.bind(context)
}})
const report={node:process.version,environment:'ANGLE / Node.js 离屏实绘，控件由 LinkeDOM 执行。未启动浏览器，不评价 CSS 排版。',renderer:gl.getParameter(gl.RENDERER),version:gl.getParameter(gl.VERSION),views:[],actions:[],errors:[]}
console.log(report.renderer,report.version)
const once=[]
const raf=fn=>once.push(fn)
Object.assign(globalThis,{document,window,self:window,innerWidth:W,innerHeight:H,devicePixelRatio:1,requestAnimationFrame:raf,cancelAnimationFrame:()=>{},matchMedia:()=>({matches:!options.has('walking')}),location:{search:'?'+options},Path2D})
const rect=(x,y,w,h)=>({left:x,right:x+w,top:y,bottom:y+h,width:w,height:h,x,y})
window.HTMLElement.prototype.getBoundingClientRect=function(){return this===dom?rect(0,0,W,H):rect(0,0,0,0)}
for(const [name,value] of Object.entries({offsetWidth:128,offsetHeight:33,clientWidth:W,clientHeight:H}))Object.defineProperty(window.HTMLElement.prototype,name,{get(){return value}})
Object.assign(dom,{getContext:kind=>kind==='webgl2'?gl:null,animate(){},setPointerCapture(i){this.captured=i},hasPointerCapture(i){return i===this.captured},releasePointerCapture(){this.captured=null}})
const archive=$('#archive')
archive.showModal=()=>archive.setAttribute('open','')
archive.close=()=>{archive.removeAttribute('open');archive.dispatchEvent(new window.Event('close'))}
const notebook=$('#notebook')
notebook.showModal=()=>notebook.setAttribute('open','')
notebook.close=()=>{notebook.removeAttribute('open');notebook.dispatchEvent(new window.Event('close'))}
const make=document.createElement.bind(document)
document.createElement=(tag,...args)=>tag==='canvas'?createCanvas(1,1):make(tag,...args)
const input=s=>{
  assert.match(s,/^\.\/(models|textures|stills)\/[^/]+$/)
  return 'public/'+s.slice(2)
}
globalThis.fetch=async s=>new Response(await readFile(input(s)))
T.TextureLoader.prototype.loadAsync=async function(src){
  const img=await loadImage(readFileSync(input(src)))
  const canvas=createCanvas(img.width,img.height)
  const ctx=canvas.getContext('2d')
  ctx.drawImage(img,0,0)
  const data=ctx.getImageData(0,0,img.width,img.height).data
  const t=new T.DataTexture(new Uint8Array(data.buffer),img.width,img.height)
  t.flipY=true;t.generateMipmaps=true;t.minFilter=T.LinearMipmapLinearFilter;t.magFilter=T.LinearFilter
  t.needsUpdate=true
  return t
}
HDRLoader.prototype.loadAsync=async function(src){
  const bytes=readFileSync(input(src))
  const {data,width,height,type}=this.parse(bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength))
  const t=new T.DataTexture(data,width,height,T.RGBAFormat,type)
  t.colorSpace=T.LinearSRGBColorSpace;t.minFilter=t.magFilter=T.LinearFilter;t.flipY=true;t.needsUpdate=true
  return t
}
// 让本机 Canvas 的路径绘制结果以 DataTexture 的形式上传。
for(const key of ['texSubImage2D','texImage2D']){
  const real=gl[key].bind(gl)
  gl[key]=(...args)=>{
    const im=args.at(-1)
    if(im&&im.getContext&&im.width&&im.height){
      const data=im.getContext('2d').getImageData(0,0,im.width,im.height).data
      args[args.length-1]=new Uint8Array(data.buffer)
      if(args.length===7)args.splice(4,0,im.width,im.height)
      else if(args.length===6)args.splice(3,0,im.width,im.height,0)
    }
    return real(...args)
  }
}
// 离线成品测试执行构建后的一体化脚本。页面只能加载从自身解压所得的 Blob。
if(embedded){
  report.offline={hash:createHash('sha256').update(markup).digest('hex'),requests:0,images:0,blocks:0}
  if(!globalThis.ProgressEvent)globalThis.ProgressEvent=class extends Event{
    constructor(type,detail){super(type);Object.assign(this,detail)}
  }
  const blobFor=src=>{
    const name=typeof src==='string'?src:src.url
    assert.match(name,/^blob:nodedata:/)
    const blob=resolveObjectURL(name)
    assert(blob&&blob.size>0,'无法解出 '+name)
    return blob
  }
  globalThis.fetch=async src=>{
    const blob=blobFor(src)
    report.offline.requests++
    return new Response(blob,{status:200,headers:{'Content-Type':blob.type,'Content-Length':String(blob.size)}})
  }
  const makeNS=document.createElementNS.bind(document)
  document.createElementNS=(ns,tag,...other)=>{
    if(tag==='canvas')return createCanvas(1,1)
    const el=makeNS(ns,tag,...other)
    if(tag!=='img')return el
    let path=''
    Object.defineProperty(el,'src',{get(){return path},set(s){
      path=s
      const blob=blobFor(s)
      blob.arrayBuffer().then(data=>loadImage(Buffer.from(data))).then(img=>{
        const src=createCanvas(img.width,img.height),ctx=src.getContext('2d')
        ctx.drawImage(img,0,0)
        el.getContext=()=>ctx
        el.width=img.width;el.height=img.height
        el.naturalWidth=img.width;el.naturalHeight=img.height
        el.complete=true
        report.offline.images++
        el.dispatchEvent(new window.Event('load'))
      }).catch(e=>{console.error(e);el.dispatchEvent(new window.Event('error'))})
    }})
    return el
  }
}
const advanced=()=>{
  const err=gl.getError()
  if(err)report.errors.push({error:err,view:window.art?.view().title})
  assert(!window.faults,window.faults?.join(', '))
  return err
}
let tick=performance.now()
function advance(n=1,delta=41.667){
  for(let i=0;i<n;i++){
    tick=Math.max(tick,performance.now())+delta
    for(const fn of once.splice(0))fn(tick)
  }
}
async function loadApp(){
  if(embedded)runInThisContext($('#entry-script').textContent,{filename:'entry-script.js'})
  else await import('../src/entry.js')
  if(options.has('introTest')){
    assert(!$('#opening').hidden&&!window.art&&!window.__files)
    assert($('#opening').textContent.includes('东京梦华录')&&!/正在[上张]灯/.test(markup))
    click('[data-note="winter"]')
    expect(notebook.hasAttribute('open')&&$('#leaf').textContent.includes('開封府絞縛山棚'),'开场读冬至后搭山的原文')
    click('[data-group="宣德楼前"]')
    click('[data-note="dragons"]')
    expect($('#leaf').textContent.includes('雙龍飛走')&&!window.art,'纪事无需运行三维')
    click('#shutNotes')
    click('#enterWater')
  }else if(!$('#opening').hidden)$('#enterFree').click()
  if(embedded){
    const main=document.querySelector('script:not([type])')
    assert(main&&main.textContent.includes('DecompressionStream'))
    const count=document.querySelectorAll('script[type="application/octet-stream"]').length
    const manifest=JSON.parse(await readFile('data/qa/validation/single-manifest.json','utf8'))
    assert.equal(count,manifest.length)
    for(const name of ['models/song.glb','textures/dragon.webp','textures/dragon-normal.webp','textures/dragon-ground.webp','textures/loom.webp','textures/fired.webp']){
      assert(manifest.some(v=>v.name===name&&v.bytes>0),name)
    }
    await runInThisContext(main.textContent,{filename:file})
    if(window.faults)throw new Error(window.faults.join(','))
    assert.equal(document.querySelectorAll('script[type="application/octet-stream"]').length,0)
    report.offline.blocks=Object.keys(window.__files).length
    assert.equal(report.offline.blocks,count)
    assert.deepEqual(Object.keys(window.__files).sort(),manifest.map(v=>v.name).sort())
  }else await import('../src/main.js')
  for(let i=0;i<1000;i++){
    if(window.faults)throw Error(window.faults.join(' / '))
    if(window.art&&!window.art.state.busy)break
    await new Promise(resolve=>setTimeout(resolve,25))
  }
  assert(window.art)
  advance()
  assert(!window.art.state.busy)
  assert.equal(document.body.dataset.ready,'true')
  advanced()
  if(embedded){
    assert(report.offline.images>0&&report.offline.requests>0)
    console.log('embedded',report.offline)
  }
}
const expect=(cond,label)=>{assert(cond,label);report.actions.push(label)}
async function snapshot(name,warm=3){
  const {state,camera,renderer,scene,draw,view,u}=window.art
  for(let j=0;j<warm;j++)draw(0)
  const error=advanced()
  const size=renderer.getDrawingBufferSize(new T.Vector2())
  const w=size.x,h=size.y
  assert(w<=Math.ceil(W*1.58)&&h<=Math.ceil(H*1.58))
  const buf=Buffer.alloc(w*h*4)
  gl.readPixels(0,0,w,h,gl.RGBA,gl.UNSIGNED_BYTE,buf)
  let sum=0,d=0,bright=0,hot=0
  for(let i=0;i<buf.length;i+=4){
    const val=(buf[i]*.2126+buf[i+1]*.7152+buf[i+2]*.0722)
    sum+=val;d+=val*val;bright+=Number(val>183);hot+=Number(val>247)
  }
  const mean=sum/(w*h),dev=Math.sqrt(d/(w*h)-mean*mean)
  const programs=renderer.info.programs
  const item={name,scene:state.id,index:state.index,title:view().title,clock:u.clock.value,gain:u.power.value,error,w,h,mean:+mean.toFixed(2),dev:+dev.toFixed(2),bright,hot,programs:programs.length,calls:renderer.info.render.calls,eye:camera.position.toArray(),look:window.art.controls.target.toArray()}
  report.views.push(item)
  console.log(name,item.title,item.clock.toFixed(3),item.error,item.mean,item.dev,item.bright,item.hot,item.programs)
  const cyan=programs.filter(p=>p.diagnostics?.runnable===false)
  assert.equal(cyan.length,0)
  assert(scene.isScene&&camera.isPerspectiveCamera)
  assert(item.eye.concat(item.look).every(Number.isFinite))
  execFileSync('ffmpeg',['-y','-hide_banner','-loglevel','error','-f','rawvideo','-pixel_format','rgba','-video_size',w+'x'+h,'-i','pipe:0','-vf','vflip,format=rgb24','-frames:v','1',out+'/'+name+'.png'],{input:buf})
  assert(mean>1&&dev>1,name+' 没有有效像素')
  await writeFile(out+'/results.json',JSON.stringify(report,null,2))
}
const click=selector=>{
  const el=$(selector)
  assert(el,'找不到 '+selector)
  el.click()
  advanced()
}
function slide(a,id='progress'){
  const el=$('#'+id)
  el.value=String(a)
  el.oninput({target:el})
  advanced()
}
async function ready(id){
  for(let i=0;i<800&&window.art.state.busy;i++)await new Promise(resolve=>setTimeout(resolve,20))
  assert.equal(window.art.state.id,id);assert.equal(window.art.state.busy,false)
  advance()
}
async function controls(){
  const A=window.art,S=A.state
  await A.select('song');await ready('song')
  expect(!$('#alternate')&&!$('#chapters')&&!$('[data-scene]'),'观景界面只显示汴京鳌山')
  expect(!await A.select('unavailable')&&A.state.id==='song','未知场景不会触发下载或跳出鳌山')
  if(!S.play)click('#play')
  click('[data-view="1"]');slide(.4)
  click('[data-view="9"]');advance()
  expect(!$('#againWater').hidden&&$('#pins').children.length===3,'翻桶机位显示短轴、拨销与摇柄')
  const w=A.model.info.winch
  const drive=(phase,kind)=>{
    const point=new T.Vector3(...w.grip).applyAxisAngle(new T.Vector3(1,0,0),phase).add(new T.Vector3(...w.hinge)).project(A.camera)
    const e=Object.assign(new window.Event(kind,{bubbles:true,cancelable:true}),{clientX:W*(1+point.x)*.5,clientY:H*(1-point.y)*.5,isPrimary:true,pointerId:24,button:0,buttons:kind==='pointerup'?0:1,pointerType:'mouse'})
    dom.dispatchEvent(e)
  }
  const reg=A.model.registry
  const atStart=reg.BucketFork.rotation.x
  drive(atStart,'pointerdown')
  expect(dom.captured===24,'可在三维画面拾取翻桶摇柄')
  for(const angle of [.99,1.34,1.71,1.08,.55,.031,1.17]){
    drive(angle,'pointermove')
    assert(Math.abs(angle-reg.BucketFork.rotation.x)<1e-6,JSON.stringify({angle,applied:reg.BucketFork.rotation.x,time:S.time,atStart,move:A.camera.position}))
    assert(Math.abs(reg.BucketFork.rotation.x-reg.Bucket.rotation.x)<1e-6)
  }
  drive(1.17,'pointerup')
  expect(!dom.captured&&!S.play,'正反向拖动拨叉，松手保留暂停')
  await snapshot('tip-fork')
  click('#againWater');advance()
  expect(S.speed===.25&&S.play&&S.time>=1.364&&S.time<1.411,'四分之一速重演倾水')
  click('[data-view="8"]');click('#againWater')
  expect(S.time===2.747&&A.view().control==='water','木柜从入水前重放')
  slide(7.434/16)
  await snapshot('water-inlet')
  const wet=A.mechanics.wet[0].mesh.material.uniforms
  const testWet=()=>{
    const backdrop=wet.liquidBackdrop.value
    return !!(backdrop?.isFramebufferTexture&&backdrop.type===T.HalfFloatType&&wet.transmit.value===1&&backdrop.image.width===A.u.resolution.value.x&&backdrop.image.height===A.u.resolution.value.y)
  }
  expect(testWet(),'入柜水帘采集本机位的半浮点背景')
  click('#gear');click('[data-quality="fast"]');A.draw(0)
  expect(!wet.liquidBackdrop.value&&wet.transmit.value===0,'流畅档释放水帘折射采样')
  click('[data-quality="fine"]');A.draw(0)
  expect(testWet(),'精细档恢复折射，取样尺寸与画面一致')
  click('[data-quality="auto"]');click('#gear');A.draw(0)
  click('[data-view="5"]')
  click('[data-view="6"]')
  expect(A.model.registry.BucketWater.visible===false,'剖视仍隐藏桶内静态水面')
  slide(10.777/16);await snapshot('water-residual')
  S.speed=1
  click('[data-view="0"]')
  assert(S.index===0&&A.city.group.visible)
  click('#relight')
  expect(S.play&&S.relight===0,'点灯从鳌山正面开始')
  click('#gear');click('[data-quality="fast"]')
  expect(A.fx.aa.enabled&&!A.fx.temporal.enabled,'流畅档切换至 FXAA')
  click('[data-quality="fine"]')
  expect(A.fx.aa.enabled&&A.fx.air.enabled&&!A.fx.temporal.enabled,'精细档固定取样位置，保留抗锯齿、景深和空气透视')
  await snapshot('song-fine')
  click('[data-quality="auto"]')
  click('#clean');expect(S.clean&&$('#ui').inert,'无界面观景')
  click('#reveal');expect(!S.clean,'还原界面')
  click('#logo');await ready('song')
  expect(A.mounted.join(',')==='song','仅挂载汴京鳌山')
  click('#gear');click('#guideAll')
  expect(S.guide===0&&S.speed===1&&S.tour&&S.play&&$('#prefs').hidden,'从设置重新开始鳌山导览')
  click('[data-view="1"]')
  expect(!S.tour&&S.guide===-1&&S.index===1,'导览可由观者接管')
}
async function run(){
  await loadApp()
  const A=window.art
  if(options.has('introTest')){
    const {introTest}=await import('./intro-test.mjs')
    return introTest({A,document,advance,click,slide,snapshot,expect,report})
  }
  if(options.has('stability')){
    const {measure}=await import('./steady-test.mjs')
    return measure({A,gl,report,options,advanced,click,snapshot})
  }
  if(testPhoto){
    const {testShutter}=await import('./shutter-test.mjs')
    await testShutter({A,dom,document,out,gl,advanced,report,click,expect,snapshot,options,make,resolveObjectURL})
    return
  }
  if(options.has('probeView')){
    const ray=new T.Raycaster()
    A.choose(0,{instant:true})
    A.draw(0)
    const faces=[]
    for(const base of [A.model.geo,A.city.geo])base.traverseVisible(o=>{if(o.isMesh&&!o.isInstancedMesh)faces.push(o)})
    for(const [x,y] of JSON.parse(options.get('probeView'))){
      ray.setFromCamera({x:2*x-1,y:1-2*y},A.camera)
      const hits=ray.intersectObjects(faces,false).slice(0,2).map(r=>[r.object.parent.name,r.object.name,r.point.toArray().map(t=>Math.round(t*100)/100)])
      console.log(x,y,hits)
    }
    return
  }
  if(options.has('film')){
    const {shoot}=await import('./film-capture.mjs')
    await shoot({A,gl,options,W,H,advanced,out})
    return
  }
  if(options.has('walkTest')){
    const {walkTest}=await import('./walk-test.mjs')
    return walkTest({A,report,click,snapshot,advance,expect,options})
  }
  if(options.has('closeups')){
    const {lenses}=await import('./lenses-test.mjs')
    return lenses({A,report,click,snapshot,advance,expect,options,ready,slide,W,H})
  }
  if(options.has('craftTest')){
    const {testCraft}=await import('./craft-test.mjs')
    return testCraft({A,report,options,click,slide,snapshot,ready,expect,W,H})
  }
  if(options.has('craft')){
    const shots=JSON.parse(await readFile(options.get('craft'),'utf8'))
    A.lock(W,H,1)
    A.controls.minDistance=.138
    for(const q of shots){
      if(q.scene&&q.scene!==A.state.id)assert(await A.select(q.scene,q.index||0))
      A.choose(q.index||0,{instant:true})
      A.controls.minDistance=.138
      A.fx.temporal.reset()
      const time=((q.frame??1)-1)/24
      const origin=q.follow?A.mechanics.track(time)[q.follow]:[0,0,0]
      const translate=p=>p.map((v,i)=>v+origin[i])
      A.paint({...q,eye:translate(q.eye),look:translate(q.look),time,exposure:q.ev??.573,aperture:q.focus??.78,
        focus:new T.Vector3(...q.eye).distanceTo(new T.Vector3(...q.look))+(q.shift||0),dt:0})
      const counts={}
      A.scene.traverseVisible(o=>{
        if(!o.isInstancedMesh||o.count<1)return
        if(/^(Lantern|Seat|Eave)_/.test(o.name))counts[o.name]=(counts[o.name]||0)+o.count
      })
      report.actions.push({shot:q.id,faces:A.renderer.info.render.triangles,counts})
      await snapshot(q.id,Number(options.get('warm')||5))
    }
    return
  }
  if(options.has('rig')){
    const {atPair}=await import('../src/paired.js')
    const tests=JSON.parse(await readFile(options.get('rig'),'utf8'))
    A.lock(W,H,1)
    for(const [i,[x,y,z,u,v,w,fov]] of tests.poses.entries()){
      for(const f of tests.frames){
        const s=atPair(tests.key,f,tests.side)
        if(A.state.id!==s.id)assert(await A.select(s.id,s.view))
        assert(A.inspectFrame({...s,eye:[x,y,z],look:[u,v,w],fov},2))
        await snapshot('pose-'+String(i).padStart(2,'0')+'-'+String(f).padStart(3,'0'),1)
      }
    }
    return
  }
  if(options.has('pairs')){
    const {capture}=await import('./pair-capture.mjs')
    await capture({A,gl,options,W,H,advanced,out})
    return
  }
  if(options.has('pair')){
    const {atPair}=await import('../src/paired.js')
    const key=options.get('pair')
    const s=atPair(key,Number(options.get('frame')),Number(options.get('side')))
    expect(s&&A.state.id===s.id&&A.state.index===s.view&&!A.state.play,'指定时刻与机位接管')
    const check=()=>A.u.clock.value===s.time&&A.state.relight===s.phase&&A.state.reverse===s.dir
    advance(3,77)
    expect(check(),'暂停时保留机关状态')
    await snapshot('pair-'+key+'-'+s.side+'-'+s.frame)
    click('#play');advance(3,62)
    expect(A.state.play&&A.u.clock.value>s.time,'三维可从该帧续演')
    return
  }
  if(options.has('entry')){
    const c=chapters[A.state.id]
    assert.equal(A.state.index,+options.get('view'))
    expect(archive.hasAttribute('open')&&$('#reading .sourceHead h3').textContent===c.entries[+options.get('entry')][1],'外部索引能直达展签')
    click('#returnView')
    expect(!archive.hasAttribute('open')&&$('#headline').textContent===c.views[A.state.index].title,'关闭展签可回到相应机位')
  }
  if(options.get('tour')==='all'){
    const S=A.state
    expect(S.guide===0&&S.play&&S.tour,'从汴京进入全卷导览')
    click('#play')
    const frozen=A.u.clock.value
    advance(3,104)
    expect(S.guide===0&&!S.play&&A.u.clock.value===frozen,'导览可暂停')
    click('#play')
    const stops=new Set(),details=new Set()
    for(const [i,r] of route.entries()){
      await ready(r.scene)
      assert.equal(S.guide,i)
      assert.equal(S.index,r.view)
      assert.equal($('#caption span').textContent,r.caption)
      let count=0
      while(S.guide===i&&count++<160){
        advance(1,109)
        if(S.guide!==i)break
        stops.add(S.index)
        if(r.detail){assert.equal(S.detail?.id,r.detail);details.add(r.detail)}
        if(count===Math.round(r.seconds*4.43))await snapshot('guide-'+String(i+1).padStart(2,'0'),1)
        advanced()
      }
      assert(count<160)
    }
    expect(report.views.length===route.length,'导览 '+route.length+' 段逐一实绘')
    expect(!S.tour&&S.guide===-1&&S.id==='song'&&S.index===0,'导览结束，回到汴京鳌山正面')
    expect(stops.size===chapters.song.views.length&&details.size===route.filter(s=>s.detail).length,'所有主机位和导览特写均已展示')
    assert.deepEqual(report.errors,[])
    report.guideDuration=tourDuration
    return
  }
  if(!options.has('all')&&!options.has('controls')){
    await snapshot('base-'+A.state.id+'-'+A.state.index);return
  }
  if(options.has('all')){
    for(const id of (options.get('all')||'song').split(',')){
      const chapter=chapters[id]
      assert(await A.select(id))
      await ready(id)
      if(A.state.play)click('#play')
      for(const [i,v] of chapter.views.entries()){
        if(options.has('only')&&!options.get('only').split(',').includes(id+'-'+i))continue
        click('[data-view="'+i+'"]')
        A.draw(.016)
        assert.equal(A.state.index,i)
        assert.equal($('#headline').textContent,v.title)
        assert.equal($('#caption span').textContent,v.caption)
        assert.equal($('.interact').hidden,!v.control)
        assert.equal($('#views').children.length,chapter.views.length)
        if(id==='song')assert.equal(A.model.registry.BucketWater.visible,false,'不能重显桶内旧水面')
        assert(Number.isFinite(A.renderer.toneMappingExposure))
        click('#history')
        assert(archive.hasAttribute('open'))
        assert.equal($('#reading .sourceHead h3').textContent,chapter.entries[v.ref][1])
        assert.equal(document.querySelectorAll('#reading section').length,chapter.entries.length)
        click('#closeBook')
        assert(!archive.hasAttribute('open'))
        await snapshot(id+'-'+i,+(options.get('warm')||4))
      }
    }
  }
  if(options.has('controls'))await controls()
  assert.deepEqual(report.errors,[])
}
try{
  await run()
  console.log('complete',report.views.length,'frames',report.errors)
}finally{
  await writeFile(out+'/results.json',JSON.stringify(report,null,2))
  gl.destroy()
}
