import {strict as assert} from 'node:assert'
import {execFileSync} from 'node:child_process'
import {writeFile} from 'node:fs/promises'
import {Vector2} from 'three'

// 用实际离屏帧缓冲实现 toBlob 和下载接收端。检测空间取样、画幅与复位。
// 下载弹窗及磁盘写入权限由真实浏览器管理，离屏测试不覆盖这部分。
export async function testShutter({A,dom,document,out,gl,advanced,report,click,expect,snapshot,options,make,resolveObjectURL}){
  const {camera,renderer,controls,state,fx}=A
  const size=()=>renderer.getDrawingBufferSize(new Vector2()).toArray()
  const now=()=>JSON.stringify([state.id,state.index,state.play,state.quality,A.u.clock.value,camera.position.toArray(),controls.target.toArray(),camera.fov,A.mechanics?.state?.theta])
  if(options.has('quick'))click('[data-quality="fast"]')
  const before=now(),normal=size()
  let blob,file,outputFrame
  const frames=[],ratios=[],jitter=[],start=performance.now()
  const old=fx.temporal.render
  fx.temporal.render=function(...args){
    const fixed=fx.temporal.fixedShot
    old.apply(this,args)
    if(!fixed)return
    frames.push(now());ratios.push(this.u.mixHistory.value)
    const p=camera.projectionMatrix.elements
    jitter.push([p[8],p[9]])
    assert.equal(fx.grade.enabled,frames.length===16)
    assert.equal(fx.bloom.enabled,frames.length===16)
    assert.equal(fx.air.uniforms.subframe.value,frames.length-1)
  }
  const create=document.createElement.bind(document)
  document.createElement=(tag,...a)=>{
    if(tag!=='a')return create(tag,...a)
    const el=make('a')
    el.click=()=>{file=el.download;blob=resolveObjectURL(el.href)}
    return el
  }
  dom.toBlob=(cb,format)=>{
    assert.equal(format,'image/png')
    const [w,h]=size()
    const query=Buffer.alloc(w*h*4)
    gl.readPixels(0,0,w,h,gl.RGBA,gl.UNSIGNED_BYTE,query)
    assert.equal(advanced(),0)
    const png=execFileSync('ffmpeg',['-nostdin','-loglevel','error','-f','rawvideo','-video_size',w+'x'+h,'-pixel_format','rgba','-i','pipe:0','-vf','vflip,format=rgb24','-frames:v','1','-f','image2pipe','-c:v','png','pipe:1'],{input:query,maxBuffer:w*h*5})
    outputFrame={w,h,bytes:png.length}
    cb(new Blob([png],{type:format}))
  }
  const previous=globalThis.setTimeout
  globalThis.setTimeout=(fn,t,...args)=>previous(fn,t,...args).unref()
  try{click('#snap')}finally{globalThis.setTimeout=previous}
  expect(file?.endsWith('.png')&&blob?.size>250000,'无界面下载取得有效 PNG 文件')
  const buf=Buffer.from(await blob.arrayBuffer()),{w,h}=outputFrame
  assert.equal(buf.readUInt32BE(16),w);assert.equal(buf.readUInt32BE(20),h)
  expect(w*h<=8300000&&Math.max(w,h)<=3840&&Math.max(w,h)>=2450,'导出保持窗口画幅及长边限制')
  expect(frames.length===16&&frames.every(x=>x===before),'16 次取样的相机和机关时间一致')
  expect(ratios.every((v,n)=>v===n/(n+1)),'每次样本按相同权重累加')
  expect(new Set(jitter.map(x=>x[0])).size===16&&new Set(jitter.map(x=>x[1])).size===16,'横纵各 16 个子像素位置')
  expect(now()===before&&normal.every((v,k)=>size()[k]===v)&&!fx.temporal.fixedShot,'保存后恢复原机位和分辨率')
  expect(fx.air.uniforms.subframe.value===0&&!fx.temporal.enabled&&fx.aa.enabled&&fx.air.enabled===!options.has('quick'),'导出后恢复固定像素中心及原有景深设置')
  const seconds=(performance.now()-start)/1000
  await writeFile(out+'/picture.png',buf)
  report.photo={file,...outputFrame,seconds,quality:state.quality,samples:frames.length,offsets:jitter}
  console.log('PNG',file,w,h,buf.length,seconds)
  await snapshot('returned',2)
}
