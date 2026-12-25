// 用原页面内嵌脚本检验球面取景与交互。ANGLE 处理真实像素，LinkeDOM 不测 CSS。
import {readFileSync,writeFileSync,mkdirSync,existsSync} from 'node:fs'
import {fileURLToPath} from 'node:url'
import {resolveObjectURL} from 'node:buffer'
import {createHash} from 'node:crypto'
import {createRequire} from 'node:module'
import {runInThisContext} from 'node:vm'
import {execFileSync} from 'node:child_process'
import {parseHTML} from 'linkedom'
import {strict as assert} from 'node:assert'
import {viewBasis,at,wrap,radians} from './roam-project.js'
process.chdir(fileURLToPath(new URL('../',import.meta.url)))
const local=createRequire(new URL('../data/qa/native/package.json',import.meta.url))
const {createWebGLRenderingContext}=local('node-gles-webgl2')
const {createCanvas,loadImage}=local('@napi-rs/canvas')
const opts=new URLSearchParams(process.argv[2]||'draft'),sw=opts.has('sw'),draft=opts.has('draft')
const dir=opts.get('dir')||(draft?'data/qa/panorama/viewer':'delivery')
const file=dir+'/附录/灯下环游.html',txt=readFileSync(file,'utf8')
const out='data/qa/panorama/'+(opts.get('report')||((draft?'trial':'full')+(sw?'-canvas':'-gl')))
const W=+(opts.get('w')||768),H=+(opts.get('h')||432)
mkdirSync(out,{recursive:true})
const hash=b=>createHash('sha256').update(b).digest('hex')
const {document,window}=parseHTML(txt)
const $=id=>document.getElementById(id),dom=$('sphere'),room=$('room')
const raf=[],run=()=>raf.splice(0).forEach(f=>f(performance.now()+2010))
const seats=JSON.parse($('seats').textContent)
const report={sha256:hash(txt),w:W,h:H,mode:sw?'canvas':'webgl2',views:[],controls:[],resolution:[],node:process.version}
const addr={hash:opts.has('direct')?'#water':'#street',search:opts.has('direct')?'?focus=2':''}
const history={replaceState(a,b,c){addr.hash=c}}
Object.assign(globalThis,{document,window,self:window,innerWidth:W,innerHeight:H,devicePixelRatio:1,requestAnimationFrame:f=>raf.push(f),cancelAnimationFrame:()=>{},matchMedia:q=>({matches:opts.has('reduced')}),location:addr,history})
const make=document.createElement.bind(document)
let gl=null,ctx=null,canvas2d=null,targetCanvas=null,frameBytes=null
if(!sw){
  const context=createWebGLRenderingContext({width:W,height:H,majorVersion:3,minorVersion:0,webGLCompatibility:true})
  gl=new Proxy({canvas:dom},{get(target,key){
    if(Object.hasOwn(target,key))return target[key]
    const value=context[key]
    if(typeof value!=='function')return value
    if(key==='createFramebuffer')return target[key]=()=>({framebuffer:context.createFramebuffer()})
    if(key==='bindFramebuffer')return target[key]=(mode,fb)=>context.bindFramebuffer(mode,fb?.framebuffer??fb)
    if(key==='deleteFramebuffer'||key==='isFramebuffer')return target[key]=fb=>value.call(context,fb?.framebuffer??fb)
    if(['texImage2D','texSubImage2D'].includes(key))return target[key]=(...args)=>{
      const img=args.at(-1)
      if(img?.pixels){
        args[args.length-1]=img.pixels
        if(args.length===7)args.splice(4,0,img.width,img.height)
        else if(args.length===6)args.splice(3,0,img.width,img.height,0)
      }
      return value.apply(context,args)
    }
    return target[key]=value.bind(context)
  }})
  report.gpu=gl.getParameter(gl.RENDERER)
}
let downloaded=[]
document.createElement=(tag,...args)=>{
  if(tag==='a'){
    let el=make(tag,...args)
    el.click=()=>downloaded.push({name:el.getAttribute("download"),blob:resolveObjectURL(el.href)})
    return el
  }
  if(tag==='canvas'&&sw){
    if(!targetCanvas){
      targetCanvas=make('canvas')
      ctx={createImageData:(w,h)=>({width:w,height:h,data:new Uint8ClampedArray(w*h*4)}),putImageData:img=>{frameBytes=img.data}}
      targetCanvas.getContext=()=>ctx
      targetCanvas.setPointerCapture=()=>{}
      targetCanvas.toBlob=f=>f(new Blob([frameBytes],{type:'image/png'}))
      return targetCanvas
    }
    return createCanvas(1,1)
  }
  return make(tag,...args)
}
window.HTMLElement.prototype.getBoundingClientRect=function(){return {left:0,top:0,width:W,height:H,right:W,bottom:H}}
window.HTMLElement.prototype.scrollIntoView=function(){}
dom.getContext=k=>k==='webgl2'?gl:null
dom.setPointerCapture=()=>{}
dom.toBlob=cb=>cb(new Blob([readPixels()],{type:'image/png'}))
$('info').showModal=()=>{$('info').open=true};$('info').close=()=>{$('info').open=false}
document.documentElement.requestFullscreen=async()=>{document.fullscreenElement=document.documentElement;document.dispatchEvent(new window.Event('fullscreenchange'))}
document.exitFullscreen=async()=>{document.fullscreenElement=null;document.dispatchEvent(new window.Event('fullscreenchange'))}
const raw=(buf,w,h)=>execFileSync('ffmpeg',['-v','error','-nostdin','-threads','2','-filter_threads','2','-i','pipe:0','-vf',`scale=${w}:${h}:flags=lanczos+full_chroma_int:in_range=full,format=rgba`,'-f','rawvideo','pipe:1'],{input:buf,maxBuffer:w*h*4+1024})

globalThis.createImageBitmap=async(b,o)=>{
  const buf=Buffer.from(await b.arrayBuffer())
  const w=o.resizeWidth,h=o.resizeHeight
  assert(w>128&&h===w/2)
  if(sw){
    const im=await loadImage(buf)
    if(im.width===w)return im
    const c=createCanvas(w,h);c.getContext('2d').drawImage(im,0,0,w,h);return c
  }
  const pix=raw(buf,w,h)
  return {width:w,height:h,isImageBitmap:true,pixels:new Uint8Array(pix.buffer,pix.byteOffset,pix.byteLength),close(){this.pixels=null}}
}
const script=[...document.querySelectorAll('script:not([type])')]
assert.equal(script.length,1)
runInThisContext(script[0].textContent,{filename:'灯下环游.js',timeout:45000})
async function wait(){
  for(let n=0;n<230;n++){
    await new Promise(r=>setTimeout(r,7))
    run()
    if(room.getAttribute('aria-busy')==='false')break
  }
  assert.equal(room.getAttribute('aria-busy'),'false')
  assert.equal(room.dataset.mode,report.mode,$('message').textContent)
  const seat=seats.find(s=>s.id===room.dataset.stop)
  const cap=sw?3072:Math.min(gl.getParameter(gl.MAX_TEXTURE_SIZE),Math.min(W,H)<600||opts.has('reduced')?6144:seat.w)
  assert.equal(+room.dataset.loaded,Math.min(seat.w,cap))
  report.resolution.push([seat.id,+room.dataset.loaded])
  run()
}
function readPixels(){
  if(sw)return Buffer.from(frameBytes)
  const data=new Uint8Array(W*H*4)
  gl.readPixels(0,0,W,H,gl.RGBA,gl.UNSIGNED_BYTE,data)
  assert.equal(gl.getError(),0)
  const result=Buffer.alloc(W*H*4)
  for(let y=0;y<H;y++)result.set(data.subarray(y*W*4,(y+1)*W*4),(H-1-y)*W*4)
  return result
}
const angles=()=>room.dataset.angles.split(',').map(Number)
const click=el=>{(typeof el==='string'?$(el):el).click();run()}
const key=k=>{window.dispatchEvent(Object.assign(new window.Event('keydown',{cancelable:true}),{key:k}));run()}
const snap=(id,pose,suffix)=>{
  const frame=readPixels(),name=(suffix||id+'-'+pose)
  let avg=0,sq=0
  for(let i=0;i<frame.length;i+=64){const y=frame[i+1]/2+frame[i]/4+frame[i+2]/4;avg+=y;sq+=y*y}
  let n=Math.ceil(frame.length/64);avg/=n
  const dev=Math.sqrt(sq/n-avg*avg)
  assert(avg>6&&avg<215&&dev>9,JSON.stringify({name,avg,dev}))
  execFileSync('ffmpeg',['-nostdin','-v','error','-y','-f','rawvideo','-pixel_format','rgba','-video_size',W+'x'+H,'-i','pipe:0','-vf','format=rgb24','-frames:v','1',out+'/'+name+'.png'],{input:frame})
  report.views.push({id,pose,name,angles:angles(),mean:avg,dev,pixels:hash(frame)})
}
await wait()
if(opts.has('direct'))assert.equal(document.querySelector('[data-pose="2"]').getAttribute('aria-pressed'),'true')
const poses=[...document.querySelectorAll('button[data-pose]')]
const all=[...document.querySelectorAll('.seat')]
const selected=(opts.get('only')||seats.map(s=>s.id).join(',')).split(',')
for(let i=0;i<seats.length;i++){
  const s=seats[i]
  if(!selected.includes(s.id))continue
  click(all[i]);await wait()
  assert.equal(room.dataset.stop,s.id)
  assert.equal($('name').textContent,s.name)
  for(let j=0;j<s.poses.length;j++){
    const [name,y,p,v,t,c,desc]=s.poses[j]
    click(poses[j]);assert.equal(poses[j].textContent,name)
    assert.equal($('copy').textContent,desc)
    assert(!$('link-'+i+'-'+j).hidden)
    const [a,b,fov,margin]=angles()
    assert(Math.abs(wrap(y-a))<.01&&Math.abs(p-b)<.01,[s.id,j,y,a,p,b])
    const basis=viewBasis(a,b,fov,W/H,margin)
    const [aa,bb]=at(basis,0,margin)
    assert(Math.abs(wrap(y-aa))<.01&&Math.abs(p-bb)<.01)
    snap(s.id,j)
  }
  if(i===0&&!opts.has('only')){
    click('download')
    const asset=downloaded.pop()
    const b=Buffer.from(await asset.blob.arrayBuffer())
    assert(asset.name.endsWith('-360.jpg')&&b.subarray(0,2400).toString().includes('GPano:ProjectionType="equirectangular"'))
    assert.equal(hash(b),hash(Buffer.from($('large-street').textContent,'base64')))
    report.controls.push('全景导出')
  }
  console.log(s.id,room.dataset.loaded,angles().slice(0,2).join(' '))
}
if(!opts.has('only')){
  const can=$('sphere')
  const t0=angles()
  click('zoom');assert(angles()[2]<t0[2])
  click('out');assert(Math.abs(t0[2]-angles()[2])<.01)
  key('ArrowRight');assert(angles()[0]!==t0[0])
  key('Home');assert.equal(poses[0].getAttribute('aria-pressed'),'true')
  const e={button:0,pointerId:4,clientX:317,clientY:201,preventDefault(){}}
  const t1=angles()
  can.onpointerdown(e);can.onpointermove({...e,clientX:208,clientY:244});can.onpointerup(e);run()
  assert(angles()[0]!==t1[0]&&angles()[1]!==t1[1])
  const two={...e,pointerType:'touch',pointerId:8,clientX:99},u={...e,pointerType:'touch'}
  can.onpointerdown(u);can.onpointerdown(two);can.onpointermove({...u,clientX:375});can.onpointerup(u);can.onpointerup(two);run()
  assert(angles()[2]<t1[2])
  const t2=angles()
  can.dispatchEvent(Object.assign(new window.Event('wheel',{cancelable:true}),{deltaY:73,deltaMode:0,clientX:W/2,clientY:H/2}));run()
  assert(angles()[2]>t2[2])
  can.ondblclick();run()
  assert.deepEqual(angles(),t1)
  click('rotate');assert.equal($('rotate').getAttribute('aria-pressed'),'true')
  click('rotate');assert.equal($('rotate').getAttribute('aria-pressed'),'false')
  click('eye');assert(!($('show').hidden));click('show');assert($('show').hidden)
  click('expand');assert(document.fullscreenElement);click('expand');assert(!document.fullscreenElement)
  click('help');assert($('info').open);click('close');assert(!$('info').open)
  click('photo');assert(downloaded.pop().name.endsWith('取景.png'))
  report.controls.push('拖动','缩放','双指','双击','回正','环视','隐去界面','全屏控件','说明','取景控件')
  key('1');key('2');key('3');await wait()
  assert.equal(room.dataset.stop,'trough')
  report.controls.push('快速切换')
}
writeFileSync(out+'/results.json',JSON.stringify(report,null,2))
console.log(report.mode,report.views.length,report.controls.length,'OK')
process.exit(0)

