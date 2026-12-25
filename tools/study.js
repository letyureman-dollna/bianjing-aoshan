(()=>{
  'use strict'
  const $=s=>document.querySelector(s),all=s=>Array.from(document.querySelectorAll(s))
  const {groups,fps,lifting}=JSON.parse($('#experiment').textContent)
  const movie=$('#movie'),player=$('#player'),screen=$('#screen'),seek=$('#seek')
  const modes=all('[data-mode]'),controls=all('[data-group]'),copies=all('article[data-copy]')
  const links=[$('#openLeft'),$('#openRight')]
  const panels=all('.metric').map(node=>({
    node,title:node.querySelector('.metricTitle'),value:node.querySelector('strong'),unit:node.querySelector('small'),
    graph:node.querySelector('.graph'),bounds:Array.from(node.querySelectorAll('.bounds span')),
    area:node.querySelector('.area'),curve:node.querySelector('.curve')
  }))
  const decimal=(v,places)=>v.toLocaleString('zh-CN',{minimumFractionDigits:places,maximumFractionDigits:places})
  const percent=v=>v*100+'%'
  const pressed=(el,on)=>el.setAttribute('aria-pressed',String(on))
  function mountLift(){
    const {volume,rise,period,rho,g}=lifting
    const scale=$('#scale'),duration=$('#period'),choices=all('[data-factor]')
    const plot=$('.plot-frame')
    const line=Array.from({length:101},(_,i)=>(i?'L':'M')+(4.2*i).toFixed(1)+' '+(114*(1-(i/100)**4)).toFixed(4)).join('')
    $('#workLine').setAttribute('d',line)
    $('#workArea').setAttribute('d',line+'L420 114Z')
    function updateLift(){
      const s=Number(scale.value)/100,t=Number(duration.value)
      const mass=volume*rho*s**3,h=rise*s,e=mass*g*h,p=e/t
      const reading=(key,value,places)=>$('#'+key).textContent=decimal(value,places)
      reading('kg',mass,3)
      reading('metres',h,3)
      reading('joules',e,2)
      reading('watts',p,2)
      $('#scaleText').textContent=scale.value+'%'
      $('#periodText').textContent=t+' 秒'
      scale.setAttribute('aria-valuetext',scale.value+'%')
      duration.setAttribute('aria-valuetext',t+' 秒')
      $('#topWatts').textContent=decimal(volume*rho*g*rise/t,2)+' 瓦'
      plot.style.setProperty('--pointX',percent(s))
      plot.style.setProperty('--pointY',percent(1-s**4))
      choices.forEach(b=>pressed(b,b.dataset.factor===String(scale.value)))
      const base=volume*rho*g*rise/period
      const frac=s===.5?'1／16':s===.3?'0.81%':decimal(s**4*100,2)+'%'
      const comparison=s===1?'把各边缩小到一半，同样时间内只需原功率的 1／16。':
        '取水周期相同时，当前功率为模型原大的 '+frac+'。'
      $('#finding').textContent=(s===1&&t===period?'按影片的节奏，平均需要 '+decimal(base/1000,2)+' 千瓦。':
        '按当前条件，平均需要 '+decimal(p,2)+' 瓦。')+comparison
    }
    scale.oninput=duration.oninput=updateLift
    choices.forEach(b=>b.onclick=()=>{scale.value=b.dataset.factor;updateLift()})
    $('#restore').onclick=()=>{scale.value='100';duration.value=String(period);updateLift()}
    updateLift()
  }
  const two=n=>String(n).padStart(2,'0')
  const time=f=>(f/fps).toFixed(2).padStart(5,'0')
  const times=[1,.5,.25,1.5]
  const frameCallback=typeof movie.requestVideoFrameCallback==='function'
  let cursor=0,group,frame=0,initial=true,rate=1,epoch=0,callback,destination,marked=[]
  let request=null,localVideo='',queuedPlay=false
  function mountMovie(source){
    movie.setAttribute('src',source)
    movie.load()
    movie.defaultPlaybackRate=movie.playbackRate=rate
  }
  function releaseMovie(){
    request?.abort()
    request=null
    queuedPlay=false
    if(localVideo)URL.revokeObjectURL(localVideo)
    localVideo=''
    player.removeAttribute('aria-busy')
  }
  async function openMovie(file,clip){
    // 对文件协议沿用原生读取。普通服务器不能按字节定位时，使用同一响应的完整内容进行本地寻帧。
    if(!/^https?:$/.test(location.protocol)||typeof fetch!=='function'||typeof URL.createObjectURL!=='function'){
      mountMovie(file)
      return
    }
    movie.removeAttribute('src')
    movie.load()
    request=new AbortController()
    player.setAttribute('aria-busy','true')
    const {signal}=request
    let url=file
    try{
      const response=await fetch(file,{headers:{Range:'bytes=0-0'},signal})
      if(response.status===200){
        if(clip!==epoch)return
        alert('正在载入影片，稍后可逐帧查看。')
        const blob=await response.blob()
        if(clip!==epoch)return
        if(blob.size)url=localVideo=URL.createObjectURL(blob)
      }else await response.body?.cancel()
    }catch(e){
      if(signal.aborted||clip!==epoch)return
    }
    if(clip!==epoch)return
    request=null
    player.removeAttribute('aria-busy')
    alert('')
    mountMovie(url)
    if(queuedPlay){queuedPlay=false;toggle()}
  }
  function graph(g,i){
    const p=panels[i],[label,unit,k]=g.metrics[i],[min,max]=g.limits[i]
    p.title.textContent=label
    p.unit.textContent=unit
    p.bounds[0].textContent=decimal(min,k)
    p.bounds[1].textContent=decimal(max,k)
    p.level=v=>.92-.84*(v-min)/(max-min||1)
    const path=g.ticks.map((row,f)=>(f?'L':'M')+(384*f/(g.frames-1)).toFixed(3)+' '+(48*p.level(row[i+2])).toFixed(3)).join('')
    p.area.setAttribute('d',path+'L384 48L0 48Z')
    p.curve.setAttribute('d',path)
  }
  function update(next){
    frame=Math.max(0,Math.min(group.frames-1,Math.round(next)||0))
    const row=group.ticks[frame],frac=frame/(group.frames-1)
    seek.value=String(frame)
    player.style.setProperty('--at',percent(frac))
    const n=String(frame+1).padStart(3,'0')
    $('#clock').textContent=time(frame)+' / '+time(group.frames)+' 秒'
    $('#count').textContent=n+' / '+group.frames+' 帧'
    seek.setAttribute('aria-valuetext','第 '+(frame+1)+' 帧，'+time(frame)+' 秒')
    const pick=group.marks.findLastIndex(([i])=>frame>=i)
    marked.forEach((el,i)=>pressed(el,pick===i))
    for(const [i,p] of panels.entries()){
      const v=row[2+i]
      p.value.textContent=decimal(v,group.metrics[i][2])
      p.graph.style.setProperty('--y',percent(p.level(v)))
    }
    links.forEach((el,i)=>{
      const q='scene='+group.scenes[i]+'&view='+row[i]+'&pair='+group.key+'&frame='+frame+'&side='+i
      el.setAttribute('href','../上元灯录.html?'+q)
      const label=group.labels[i][String(row[i])]
      el.setAttribute('aria-label','从第 '+(frame+1)+' 帧进入'+(i?'右':'左')+'景，'+label)
      el.setAttribute('title',label)
    })
    $('#prev').disabled=frame===0
    $('#next').disabled=frame===group.frames-1
    $('#bigPlay').hidden=!initial||frame!==0||!movie.paused
  }
  function alert(message){
    $('#err').hidden=!message
    $('#err').textContent=message
  }
  function status(){
    const running=!movie.paused&&!movie.ended
    const text=running?'暂停':frame===group.frames-1?'重播':'播放'
    player.classList.toggle('playing',running)
    $('#play').setAttribute('aria-label',text)
    $('#toggleScreen').setAttribute('aria-label',text)
    $('#bigPlay').hidden=running||!initial||frame!==0
  }
  function stopCallback(){
    if(callback!==undefined){
      if(frameCallback)movie.cancelVideoFrameCallback?.(callback)
      else cancelAnimationFrame(callback)
      callback=undefined
    }
  }
  function follow(){
    stopCallback()
    if(movie.paused||movie.ended)return
    const local=epoch
    const refresh=(_,meta)=>{
      if(local!==epoch||movie.paused||movie.ended)return
      callback=undefined
      if(!movie.seeking&&destination===undefined)update(meta?Math.round(meta.mediaTime*fps):Math.floor(movie.currentTime*fps+.00001))
      follow()
    }
    callback=frameCallback?movie.requestVideoFrameCallback(refresh):requestAnimationFrame(refresh)
  }
  const seekTime=n=>(n+.025)/fps
  function go(n,hold=true){
    initial=false
    if(hold){queuedPlay=false;movie.pause()}
    update(n)
    destination=frame
    if(!request&&movie.readyState>=1){
      const t=seekTime(destination)
      if(Math.abs(t-movie.currentTime)<.0001)destination=undefined
      else movie.currentTime=t
    }
    status()
  }
  function pauseHere(){
    if(movie.paused)return
    const at=frame
    movie.pause()
    go(at)
  }
  function toggle(){
    if(request){
      queuedPlay=!queuedPlay
      alert(queuedPlay?'载入后自动播放。':'正在载入影片，稍后可逐帧查看。')
      return
    }
    if(!movie.paused){pauseHere();return}
    alert('')
    if(movie.ended||frame===group.frames-1)go(0,false)
    initial=false
    movie.playbackRate=rate
    const clip=epoch
    const p=movie.play()
    if(p)p.catch(e=>{
      if(clip===epoch&&e.name!=='AbortError')alert('影片暂时无法播放。请完整解压展映包，或从下方单独打开本段影片。')
    })
    status()
  }
  function setMode(mode){
    player.dataset.modeName=mode
    modes.forEach(b=>pressed(b,b.dataset.mode===mode))
  }
  function load(i,requested=0){
    epoch++
    stopCallback()
    movie.pause()
    releaseMovie()
    cursor=i
    group=groups[i]
    destination=undefined
    initial=true
    alert('')
    $('#title').textContent=group.title
    $('#era').textContent=group.era+'　／　'+two(i+1)
    $('#question').textContent=group.question
    $('#advance').textContent='下一组　'+groups[(i+1)%groups.length].short+'　→'
    controls.forEach((b,k)=>pressed(b,i===k))
    copies.forEach(el=>el.hidden=el.dataset.copy!==group.key)
    setMode('both')
    $('#leftName').textContent=group.sides[0]
    $('#rightName').textContent=group.sides[1]
    movie.setAttribute('aria-label',group.sides.join('，对照，'))
    movie.setAttribute('poster',group.poster)
    seek.max=String(group.frames-1)
    $('#ticks').replaceChildren()
    $('#marks').replaceChildren()
    marked=group.marks.map(([idx,title])=>{
      const b=document.createElement('button'),s=document.createElement('span')
      b.dataset.index=String(idx);s.textContent=time(idx)
      b.append(s,title);b.title='停在第 '+(idx+1)+' 帧'
      b.onclick=()=>go(idx)
      $('#marks').append(b)
      const mark=document.createElement('i')
      mark.style.left=percent(idx/(group.frames-1))
      $('#ticks').append(mark)
      return b
    })
    for(let j=0;j<3;j++)graph(group,j)
    update(0)
    status()
    openMovie(group.video,epoch)
    if(requested>0)go(requested)
  }
  function choose(i){
    load(i)
    // 文件协议下部分浏览器禁用修改历史，页面切换仍可用。
    try{
      const base=location.href.split('#')[0].split('?')[0]
      history.replaceState(null,'',base+'#'+group.key)
    }catch{}
  }
  function resolve(){
    const i=groups.findIndex(g=>g.key===location.hash.slice(1))
    const m=location.href.match(/[?&]frame=(\d+)/)
    load(i===-1?0:i,m?Number(m[1]):0)
  }
  movie.addEventListener('loadedmetadata',()=>{
    if(request)return
    if(movie.videoWidth&&Math.abs(movie.videoWidth/movie.videoHeight-32/9)>.02)alert('画幅与双景设定不同，请核对影片文件。')
    if(destination!==undefined)movie.currentTime=seekTime(destination)
    movie.playbackRate=rate
  })
  movie.addEventListener('seeked',()=>{
    if(movie.seeking)return
    if(destination!==undefined&&Math.abs(movie.currentTime*fps-destination)>.6)return
    if(destination!==undefined)update(destination)
    destination=undefined
    if(!movie.paused)follow()
  })
  movie.addEventListener('play',()=>{status();follow()})
  movie.addEventListener('pause',()=>{stopCallback();status()})
  movie.addEventListener('ended',()=>{stopCallback();update(group.frames-1);status()})
  movie.addEventListener('error',()=>{if(request)return;alert('影片未能载入。请保留同目录下的“机关对照”文件夹，也可用下方链接打开三维场景。');status()})
  movie.addEventListener('timeupdate',()=>{
    if(!movie.paused&&!movie.seeking&&destination===undefined&&!frameCallback)update(Math.floor(movie.currentTime*fps+.00001))
  })
  controls.forEach((b,i)=>b.onclick=()=>choose(i))
  modes.forEach(b=>b.onclick=()=>setMode(b.dataset.mode))
  $('#advance').onclick=()=>{choose((cursor+1)%groups.length);$('.headline').scrollIntoView({block:'start'})}
  $('#toggleScreen').onclick=$('#play').onclick=toggle
  $('#prev').onclick=()=>go(frame-1)
  $('#next').onclick=()=>go(frame+1)
  $('#loop').onclick=()=>{
    movie.loop=!movie.loop
    pressed($('#loop'),movie.loop)
  }
  $('#rate').onclick=()=>{
    rate=times[(times.indexOf(rate)+1)%times.length]
    movie.defaultPlaybackRate=movie.playbackRate=rate
    $('#rate').textContent=rate+' ×'
    $('#rate').setAttribute('aria-label','播放速度 '+rate+' 倍')
  }
  const full=$('#full')
  if(player.requestFullscreen&&document.fullscreenEnabled){
    full.hidden=false
    full.onclick=async()=>{
      try{
        if(document.fullscreenElement)await document.exitFullscreen()
        else await player.requestFullscreen()
      }catch{}
    }
    document.addEventListener('fullscreenchange',()=>{
      const label=document.fullscreenElement?'退出全屏':'全屏'
      full.title=label
      full.setAttribute('aria-label',label)
    })
  }
  seek.oninput=()=>go(+seek.value)
  for(const a of links)a.addEventListener('click',pauseHere)
  window.addEventListener('keydown',e=>{
    if(e.metaKey||e.ctrlKey||e.altKey||e.defaultPrevented)return
    const target=e.target?.localName
    if(target==='input'&&e.target!==seek)return
    if(e.key===' '&&target!=='button'&&target!=='a'){e.preventDefault();toggle()}
    if(e.key==='ArrowLeft'||e.key==='ArrowRight'){
      e.preventDefault()
      go(frame+(e.key==='ArrowLeft'?-1:1)*(e.shiftKey?fps:1))
    }
  })
  window.addEventListener('hashchange',resolve)
  document.addEventListener('visibilitychange',()=>{if(document.hidden){queuedPlay=false;pauseHere()}})
  mountLift()
  resolve()
})()

