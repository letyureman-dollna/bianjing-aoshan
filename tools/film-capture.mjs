// 三维场景按曝光时间细分取样。先在半浮点线性光空间积累，再做色调映射。
// 题签和净画分别编码，使用同一次三维渲染。脚本全程不需要浏览器。
import * as T from 'three'
import {renderInputs} from './render-inputs.mjs'
import {Pass,FullScreenQuad} from 'three/addons/postprocessing/Pass.js'
import {readFile,writeFile,mkdir,rename,stat,unlink} from 'node:fs/promises'
import {strict as assert} from 'node:assert'
import {basename} from 'node:path'
import {createRequire} from 'node:module'
import {createHash} from 'node:crypto'
import {spawn,execFileSync} from 'node:child_process'
import {once} from 'node:events'
import {cycle} from '../src/mechanics.js'
const local=createRequire(new URL('../data/qa/native/package.json',import.meta.url))
const {createCanvas,ImageData,GlobalFonts}=local('@napi-rs/canvas')
const fps=24
const clamp=x=>Math.max(0,Math.min(1,x))
const smooth=t=>(t=clamp(t),t*t*(3-2*t))
const sha=s=>createHash('sha256').update(s).digest('hex')
const exists=async f=>!!(await stat(f).catch(()=>false))
async function keep(f){
  if(await exists(f))await unlink(f)
}
class Shutter extends Pass {
  constructor(w,h){
    super()
    const target=()=>new T.WebGLRenderTarget(w,h,{type:T.HalfFloatType,depthBuffer:false})
    this.back=target()
    this.front=target()
    this.u={tex:{value:null},prior:{value:null},weight:{value:1},flip:{value:0}}
    this.quad=new FullScreenQuad(new T.ShaderMaterial({
      uniforms:this.u,depthTest:false,depthWrite:false,blending:T.NoBlending,
      vertexShader:`varying vec2 vUV;
      void main(){ vUV=uv;gl_Position=vec4(position.xy,0.,1.); }`,
      fragmentShader:`uniform sampler2D tex,prior;
      uniform float weight,flip;
      varying vec2 vUV;
      void main(){
        vec2 p=vec2(vUV.x, mix(vUV.y,1.-vUV.y,flip));
        vec3 c=texture2D(tex,p).rgb;
        if(weight<1.)c=mix(texture2D(prior,p).rgb,c,weight);
        gl_FragColor=vec4(c,1.);
      }`
    }))
  }
  render(renderer,write,read){
    this.u.tex.value=read.texture
    this.u.prior.value=this.back.texture
    this.u.weight.value=1/(this.sub+1)
    this.u.flip.value=this.sub===this.taps-1?1:0
    this.needsSwap=!!this.u.flip.value
    renderer.setRenderTarget(this.needsSwap?write:this.front)
    this.quad.render(renderer)
    const temp=this.front;this.front=this.back;this.back=temp
  }
  dispose(){this.back.dispose();this.front.dispose();this.quad.dispose();this.quad.material.dispose()}
}
function writing(a,ctx,w){
  return {k:0,s:null,
    project(pos){
      const nd=a.camera.position.clone().fromArray(pos).project(a.camera)
      return [(1+nd.x)*1920,(1-nd.y)*1080]
    },
    letter(text,x,y,size,gap,side,color){
      ctx.fillStyle=color;ctx.font=size+'px SyCinema';ctx.textAlign='left'
      let letters=Array.from(text)
      const widths=letters.map(ch=>ctx.measureText(ch).width)
      const length=widths.reduce((a,b)=>a+b,0)+gap*(letters.length-1)
      if(side==='center')x-=length*.5
      if(side==='right')x-=length
      for(let i=0;i<letters.length;i++){ctx.fillText(letters[i],x,y);x+=widths[i]+gap}
    },
    tag(title,pos,dx,dy,t){
      if(t<=0)return
      const [x,y]=this.project(pos)
      const cx=x+dx,cy=y+dy,s=Math.sign(dx)
      ctx.save()
      ctx.globalAlpha=clamp(t)
      ctx.shadowColor='rgba(0,0,0,.93)';ctx.shadowBlur=10*w/3840
      ctx.lineWidth=3.2;ctx.strokeStyle='#f7db9a'
      ctx.fillStyle='#fff0cc';ctx.beginPath();ctx.arc(x,y,9,0,2*Math.PI);ctx.fill()
      ctx.beginPath();ctx.arc(x,y,18,0,2*Math.PI);ctx.stroke()
      ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(cx,cy);ctx.lineTo(cx+s*75,cy);ctx.stroke()
      this.letter(title,cx+s*103,cy+19,57,4,s>0?'left':'right','#fff2cc')
      ctx.restore()
    },
    caption(f){
      const {s,k}=this
      const sec=(f+.5)/fps,left=s.seconds-sec
      ctx.save()
      ctx.scale(w/3840,w/3840)
      const title=s.type==='title',end=s.type==='end',center=title||end
      const alpha=smooth((sec-(title?.95:.17))/(center?.91:.45))*smooth((left-.058)/(end?1.4:.48))
      if(s.caption&&alpha>0){
        const side=center?'center':s.side||'left'
        const px=center?1920:side==='left'?202:3638
        const g=ctx.createLinearGradient(0,center?1267:1448,0,2160)
        g.addColorStop(0,'rgba(4,9,17,0)');g.addColorStop(.51,'rgba(4,9,17,.435)');g.addColorStop(.84,'rgba(4,8,12,.779)');g.addColorStop(1,'rgba(4,8,13,.825)')
        ctx.globalAlpha=alpha;ctx.fillStyle=g;ctx.fillRect(0,1220,3840,960)
        ctx.shadowColor='rgba(0,0,0,.88)';ctx.shadowBlur=24*w/3840;ctx.shadowOffsetY=3*w/3840
        if(center){
          this.letter(s.caption[1],px,1818+22*(1-alpha),title?229:148,title?47:34,side,'#fff2d2')
          this.letter(s.caption[0],px,1957+14*(1-alpha),57,14,side,'#f3cf91')
        }else{
          this.letter(s.caption[0],px,1813+14*(1-alpha),56,7,side,'#f4cd88')
          this.letter(s.caption[1],px,1957+30*(1-alpha),94,9,side,'#fff4d9')
        }
      }
      if(s.section){
        this.tag('贮水木柜',[0,21.86,-11.414],-250,-176,alpha)
        this.tag('引水管',[8.44,8.485,-1.825],336,84,alpha*smooth((sec-.75)/.54))
      }
      if(k===1||end){
        const a=k===1?1-smooth((sec-.024)/.85):1-smooth((left-.24)/1.73)
        if(a>0){ctx.globalAlpha=a;ctx.fillStyle='#03060a';ctx.fillRect(0,0,3840,2160)}
      }
      ctx.restore()
    },
  }
}

function render(a,s,f,dt){
  let frames=s.seconds*fps
  if(s.insert){
    // 切镜发生在相邻两次快门之间，保持动作时间连续。
    if(Math.round(f)>=s.insert.frame){
      f-=s.insert.frame
      frames-=s.insert.frame
      s=s.insert
    }else frames=s.insert.frame
    a.state.index=s.view
  }
  const sec=f/fps,progress=clamp((f+.5)/frames)
  const u=.42*progress+.58*smooth(progress)
  const v=s.from.map((x,i)=>x+(s.to[i]-x)*u)
  const time=s.start+s.rate*sec
  if(s.trackBucket){
    const y=1.139+22.581*cycle(time).lift
    v[1]=y+4.628;v[4]=y+.361
  }
  const phase=s.phase?clamp(s.phase[0]+(s.phase[1]-s.phase[0])*progress):1
  a.paint({eye:v.slice(0,3),look:v.slice(3,6),fov:v[6],time,phase,
    direction:s.direction||0,exposure:s.ev,aperture:s.aperture||0,dt})
}
const fontProgram=String.raw`from fontTools.ttLib import TTFont
import json,sys,io
a=TTFont('public/fonts/shangyuan.woff2',recalcTimestamp=False)
s='贮水木柜引水管'+''.join(''.join(x['caption'] or []) for x in json.load(open('art/cinema/shots.json')))
chars=a.getBestCmap()
assert all(ord(c) in chars or c.isspace() for c in s), [c for c in s if ord(c) not in chars]
a.flavor=None
b=io.BytesIO();a.save(b);sys.stdout.buffer.write(b.getvalue())
`
function channel(w,h,path){
  const flags=['-hide_banner','-loglevel','error','-nostdin','-xerror','-y','-f','rawvideo','-pixel_format','rgba','-video_size',w+'x'+h,'-framerate','24','-i','pipe:0',
    '-an','-filter_threads','2','-vf','scale=iw:ih:flags=lanczos+accurate_rnd+full_chroma_int:in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p,setsar=1,setparams=color_primaries=bt709:color_trc=iec61966-2-1:colorspace=bt709:range=tv',
    '-c:v','libx264','-profile:v','high','-level:v','5.1','-crf','14.5','-preset','medium','-pix_fmt','yuv420p','-threads','5','-refs','3','-bf','0','-g','48','-sc_threshold','0',
    '-maxrate','140M','-bufsize','180M','-color_range','tv','-color_primaries','bt709','-colorspace','bt709','-color_trc','iec61966-2-1','-f','h264',path]
  const child=spawn('ffmpeg',flags,{stdio:['pipe','inherit','inherit']})
  const done=once(child,'close')
  let failure=null
  child.stdin.on('error',e=>failure=e)
  return {
    path,
    async push(buf){
      if(failure)throw failure
      await new Promise((resolve,reject)=>child.stdin.write(buf,e=>e?reject(e):resolve()))
    },
    async finish(){
      child.stdin.end()
      const [exit,sig]=await done
      assert.equal(exit,0,'编码中止 '+sig)
      if(failure)throw failure
    },
    cancel(){child.stdin.destroy();child.kill('SIGTERM')}
  }
}
const length=async file=>(await stat(file)).size
async function validate(file,w,h,count){
  const probe=JSON.parse(execFileSync('ffprobe',['-loglevel','error','-count_frames','-show_streams','-of','json',file])).streams[0]
  assert.equal(probe.width,w);assert.equal(probe.height,h)
  assert.equal(Number(probe.nb_read_frames),count)
  assert.equal(probe.color_space,'bt709')
  assert.equal(probe.color_transfer,'iec61966-2-1')
  assert.equal(probe.color_primaries,'bt709')
  assert.equal(probe.has_b_frames,0)
  return {bytes:await length(file),digest:sha(await readFile(file))}
}
export async function shoot({A:a,gl,options,W:w,H:h,advanced,out}){
  const shots=JSON.parse(await readFile('art/cinema/shots.json'))
  const list=options.get('film')==='all'?shots.map((s,i)=>i+1):options.get('film').split(',').map(Number)
  assert(list.length&&list.every(n=>Number.isInteger(n)&&n>0&&n<=shots.length))
  const board=options.has('board'),test=options.has('test')
  const taps=Number(options.get('samples')||(board?3:8))
  assert(taps>0&&taps<=32&&Number.isInteger(taps))
  assert.equal(w*9,h*16)
  if(!board&&!test)assert(w===3840&&taps>=4)
  const dest=board||test?out:'data/qa/film/revised'
  for(const path of [dest,dest+'/clean',dest+'/reels',dest+'/review'])await mkdir(path,{recursive:true})
  const font=execFileSync('python3',['-c',fontProgram],{maxBuffer:5000000})
  assert(GlobalFonts.register(font,'SyCinema'))
  const surface=createCanvas(w,h)
  const canvas=surface.getContext('2d')
  canvas.font='56px SyCinema'
  assert(Math.abs(canvas.measureText('山后辘轳').width-224)<.25)
  const ink=writing(a,canvas,w)
  const bytes=Buffer.alloc(w*h*4)
  const im=new ImageData(new Uint8ClampedArray(bytes.buffer,bytes.byteOffset,bytes.byteLength),w,h)
  const sig=await renderInputs(['tools/film-capture.mjs','art/cinema/shots.json'])
  a.lock(w,h,1)
  a.u.power.value=1
  const shutter=new Shutter(w,h)
  const composer=a.fx.composer
  const position=composer.passes.indexOf(a.fx.grade)+1
  assert(position>0)
  composer.insertPass(shutter,position)
  const sd=options.get('shutter')?Number(options.get('shutter')):.527
  for(const k of list){
    const s=shots[k-1],number=String(k).padStart(2,'0')
    const total=s.seconds*fps
    assert(Number.isInteger(total))
    const count=test?Math.min(+(options.get('test')||14),total):total
    const frames=board?(options.get('samplesAt')?options.get('samplesAt').split(',').map(Number):[.052,.28,.508,.741,.913].map(p=>Math.floor(total*p))):Array.from({length:count},(_,i)=>i)
    assert(frames.every(f=>Number.isInteger(f)&&f>=0&&f<total))
    const files=['reels','clean'].map(tag=>dest+'/'+tag+'/'+number+'.h264')
    const plan=sha(JSON.stringify([sig,s,w,h,taps,count,sd]))
    let ready=true
    for(const path of files){
      if(!await exists(path)||!await exists(path+'.json')){ready=false;break}
      const m=JSON.parse(await readFile(path+'.json'))
      if(m.plan!==plan||m.bytes!==await length(path)||m.digest!==sha(await readFile(path))){ready=false;break}
    }
    if(ready&&!options.has('force')&&!board){console.log('已核对，跳过',number);continue}
    assert(await a.select(s.scene,s.view))
    a.controls.minDistance=.138
    const start=performance.now()
    a.fx.temporal.reset()
    a.fx.air.uniforms.aoGain.value=1.097
    a.fx.air.uniforms.fogGain.value=1.058
    ink.k=k;ink.s=s
    shutter.taps=1;shutter.sub=0
    for(let i=0;i<5;i++)render(a,s,0,0)
    assert.equal(advanced(),0)
    const channels=[]
    if(!board){
      for(const path of files){
        await keep(path);await keep(path+'.json')
        channels.push(channel(w,h,path))
      }
    }
    const stats=[]
    try{
      console.log('开镜',number,s.scene,frames.length,'帧',w,h,taps)
      shutter.taps=taps
      for(const f of frames){
        if(board||s.insert?.frame===f){
          a.fx.temporal.reset()
          a.renderer.shadowMap.needsUpdate=true
          shutter.taps=1;shutter.sub=0
          for(let j=0;j<3;j++)render(a,s,f,0)
          shutter.taps=taps
        }
        for(let u=0;u<taps;u++){
          shutter.sub=u
          render(a,s,f+((u+.5)/taps-.5)*sd,1/fps/taps)
        }
        assert.equal(advanced(),0)
        gl.readPixels(0,0,w,h,gl.RGBA,gl.UNSIGNED_BYTE,bytes)
        assert.equal(advanced(),0)
        if(im.data.buffer!==bytes.buffer)im.data.set(bytes)
        let mean=0,ss=0,n=0,hot=0
        for(let i=0;i<bytes.length;i+=4*113){
          const value=bytes[i]*.2126+bytes[i+1]*.7152+bytes[i+2]*.0722
          mean+=value;ss+=value*value;n++;hot+=value>=248?1:0
        }
        mean/=n
        const std=Math.sqrt(ss/n-mean*mean)
        assert(mean>1&&mean<207&&std>2,'异常亮度 '+k+' '+f+' '+mean+' '+std)
        const row={f,y:+mean.toFixed(3),std:+std.toFixed(3),hot:+(hot/n).toFixed(6),t:+a.u.clock.value.toFixed(6)}
        stats.push(row)
        canvas.putImageData(im,0,0)
        const step=String(f).padStart(3,'0')
        const title=dest+'/review/'+number+'-'+step
        const keepFrame=board||[0,Math.floor(total*.16),Math.floor(total*.50),Math.floor(total*.84),total-1,s.insert?.frame,s.insert?.frame-1].includes(f)
        if(keepFrame)await writeFile(title+'-clean.jpg',surface.toBuffer('image/jpeg',93))
        if(!board)await channels[1].push(bytes)
        ink.caption(f)
        if(keepFrame)await writeFile(title+'.jpg',surface.toBuffer('image/jpeg',94))
        if(!board){
          const labelled=canvas.getImageData(0,0,w,h).data
          await channels[0].push(Buffer.from(labelled.buffer,labelled.byteOffset,labelled.byteLength))
        }
        if(f%24===0||f===count-1||board)console.log('帧',number,f,row.y,row.std,((performance.now()-start)/1000).toFixed(2))
      }
      await Promise.all(channels.map(v=>v.finish()))
    }catch(e){channels.forEach(v=>v.cancel());throw e}
    await writeFile(dest+'/review/'+number+'.json',JSON.stringify({stats,plan,sig},null,2))
    for(const ch of channels){
      const v=await validate(ch.path,w,h,count)
      const desc={plan,sig,shot:s,count,width:w,height:h,fps,samples:taps,...v}
      await writeFile(ch.path+'.json',JSON.stringify(desc,null,2))
    }
    console.log('收镜',number,frames.length,((performance.now()-start)/1e3).toFixed(2),'秒')
  }
  composer.removePass(shutter);shutter.dispose()
}



