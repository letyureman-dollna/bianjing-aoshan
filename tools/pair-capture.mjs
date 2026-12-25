// 双机位均由 src/main.js 的 inspectFrame 绘制。依次保存无损母带，合成一条同帧宽视频。
// 使用方法见《源码构建》。board 只抽取关键时刻，不改动已交付影片。
import {renderInputs} from './render-inputs.mjs'
import {pairs,pairFps,atPair} from '../src/paired.js'
import {spawn,execFileSync} from 'node:child_process'
import {mkdir,writeFile,readFile,rename,stat,unlink} from 'node:fs/promises'
import {createHash} from 'node:crypto'
import {strict as assert} from 'node:assert'
import {once} from 'node:events'

const pilots={
  water:[0,58,104,140,154,162,179,192,228,249,267,311,337],
  tip:[0,46,70,101,128,158,184,199,224,256,284],
}
const codec=['-hide_banner','-loglevel','error','-nostdin','-y']
const probe=file=>JSON.parse(execFileSync('ffprobe',['-v','error','-select_streams','v','-count_frames','-show_streams','-of','json',file])).streams[0]
const digest=s=>createHash('sha256').update(s).digest('hex')
const exists=async(path)=>!!await stat(path).catch(()=>null)
async function retain(path){
  if(await exists(path))await unlink(path)
}
async function run(args){
  const child=spawn('ffmpeg',codec.concat(args),{stdio:['ignore','inherit','inherit']})
  const [code,signal]=await once(child,'close')
  assert.equal(code,0,'ffmpeg '+signal)
}
function validate(file,width,height,frames){
  const stream=probe(file)
  assert.equal(stream.width,width);assert.equal(stream.height,height)
  assert(+stream.nb_read_frames===frames&&stream.r_frame_rate===pairFps+'/1')
}
const signature=()=>renderInputs(['tools/pair-capture.mjs'])
export async function capture({A,gl,options,W,H,advanced,out}){
  const list=options.get('pairs')==='all'?Object.keys(pairs):options.get('pairs').split(',')
  const board=options.has('board')
  const root=board?out:'data/qa/studies'
  const prefix='delivery/附录/机关对照'
  const taps=Number(options.get('samples')||(board?3:6))
  const sides=options.has('side')?[Number(options.get('side'))]:[0,1]
  const code=await signature()
  assert(sides.every(s=>[0,1].includes(s))&&Number.isInteger(taps)&&taps>=1&&taps<=32)
  assert(W*9===16*H)
  if(!board)assert(W===1920&&H===1080,'正式双机位按 1920 × 1080 输出')
  await mkdir(root,{recursive:true})
  if(!board)await mkdir(prefix,{recursive:true})
  A.lock(W,H,1)
  for(const key of list){
    const spec=pairs[key]
    assert(spec&&pilots[key])
    const count=spec.frames
    const frames=board?(options.get('times')?.split(',').map(Number)||pilots[key]):Array.from({length:count},(_,i)=>i)
    const raw=['-f','rawvideo','-pixel_format','rgba','-video_size',W+'x'+H,'-framerate',String(pairFps),'-i','pipe:0','-vf','vflip']
    const file=s=>root+'/'+key+'-'+s
    for(const side of sides){
      const name=file(side),report=name+'.json',master=name+'.mkv'
      const first=atPair(key,0,side)
      const planned=frames.map(f=>atPair(key,f,side))
      const plan=digest(JSON.stringify({code,key,W,H,taps,planned}))
      if(!board&&await exists(report)&&await exists(master)){
        const prior=JSON.parse(await readFile(report))
        if(prior.plan===plan&&prior.bytes===(await stat(master)).size){
          try{validate(master,W,H,count);console.log('保持母带',master);continue}catch(e){console.error(e.message)}
        }
      }
      const start=performance.now()
      assert(await A.select(first.id,first.view))
      const rows=[]
      let ff,closed,err
      if(!board){
        await retain(master);await retain(report)
        ff=spawn('ffmpeg',codec.concat(raw,['-an','-c:v','libx264rgb','-preset','veryfast','-crf','0','-pix_fmt','bgr0','-threads','4','-g','24',master]),{stdio:['pipe','inherit','inherit']})
        closed=once(ff,'close')
        ff.stdin.on('error',e=>err=e)
      }
      for(const s of planned){
        assert(A.inspectFrame(s,taps))
        assert.equal(advanced(),0)
        assert.equal(A.state.index,s.view)
        assert.equal(A.u.clock.value,s.time)
        assert.equal(A.fx.temporal.samples,taps)
        const buf=Buffer.allocUnsafe(W*H*4)
        gl.readPixels(0,0,W,H,gl.RGBA,gl.UNSIGNED_BYTE,buf)
        assert.equal(advanced(),0)
        let y=0,v=0,n=0
        for(let i=0;i<buf.length;i+=4*71){
          const l=buf[i]*.2126+buf[i+1]*.7152+buf[i+2]*.0722
          y+=l;v+=l*l;n++
        }
        y/=n
        const dev=Math.sqrt(v/n-y*y)
        assert(y>1&&dev>.5,'异常画面 '+key+' '+side+' '+s.frame+' 亮度 '+y)
        const record={f:s.frame,t:s.time,v:s.view,y:+y.toFixed(3),std:+dev.toFixed(3),pixel:digest(buf),eye:A.camera.position.toArray(),look:A.controls.target.toArray(),fov:A.camera.fov}
        rows.push(record)
        if(board){
          execFileSync('ffmpeg',codec.concat(raw,['-frames:v','1','-pix_fmt','rgb24',root+'/'+key+'-'+String(s.frame).padStart(3,'0')+'-'+side+'.png']),{input:buf})
        }else{
          if(err)throw err
          if(!ff.stdin.write(buf))await once(ff.stdin,'drain')
        }
        if(board||s.frame%24===0||s.frame===count-1)console.log(key,side,s.frame,s.view,record.y,record.std,((performance.now()-start)/1000).toFixed(2)+'s')
      }
      if(!board){
        ff.stdin.end()
        const [code]=await closed
        assert.equal(code,0)
        validate(master,W,H,count)
      }
      const bytes=board?0:(await stat(master)).size
      await writeFile(report,JSON.stringify({plan,code,key,side,scene:first.id,W,H,taps,fps:pairFps,bytes,frames:rows}))
    }
    if(board||sides.length<2)continue
    const target=prefix+'/'+key+'.mp4',tmp=root+'/'+key+'-wide.mp4'
    const left=JSON.parse(await readFile(file(0)+'.json')),right=JSON.parse(await readFile(file(1)+'.json'))
    assert(left.frames.every((r,i)=>r.f===i&&right.frames[i].f===i&&r.t===right.frames[i].t))
    const ready=root+'/'+key+'-wide.json'
    if(await exists(ready)&&await exists(target)){
      const prior=JSON.parse(await readFile(ready))
      if(prior.left===left.plan&&prior.right===right.plan&&prior.bytes===(await stat(target)).size){
        try{validate(target,2*W,H,count);console.log('保持对照',target);continue}catch(e){console.error(e.message)}
      }
    }
    await retain(tmp)
    const vf='[0:v][1:v]hstack=inputs=2,scale=iw:ih:out_color_matrix=bt709:in_range=pc:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p'
    await run(['-threads','3','-i',file(0)+'.mkv','-threads','3','-i',file(1)+'.mkv','-filter_complex_threads','3','-filter_complex',vf,'-an','-c:v','libx264','-crf','15','-g','12','-preset','medium','-threads','5','-pix_fmt','yuv420p','-r',String(pairFps),'-video_track_timescale','24000','-color_primaries','bt709','-colorspace','bt709','-color_trc','iec61966-2-1','-color_range','tv','-movflags','+faststart',tmp])
    validate(tmp,2*W,H,count)
    await retain(target);await retain(ready);await rename(tmp,target)
    const entry={left:left.plan,right:right.plan,bytes:(await stat(target)).size,frames:count}
    await writeFile(ready,JSON.stringify(entry))
    console.log('完成对照',key,entry.bytes)
  }
}
