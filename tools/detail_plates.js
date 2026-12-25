// 图集可直接从磁盘打开。缩放以鼠标或双指中心为锚点，放大后限制在图像边缘内。
(()=>{
  const $=s=>document.querySelector(s),all=s=>Array.from(document.querySelectorAll(s))
  const tabs=all('button[data-pick]'),plates=all('a[data-key]'),box=$('#loupe')
  const glass=$('#glass'),photo=$('#photo'),zoom=$('#zoom')
  let sequence=plates,active=null,lastFocus=null,scale=1,x=0,y=0,anchor=null,incoming=false
  const pointers=new Map()
  const clamp=(n,max)=>Math.max(-max,Math.min(max,n))
  const boxSize=()=>{
    const {width:w,height:h}=glass.getBoundingClientRect()
    const native=Math.max(1.08,photo.naturalWidth/w,photo.naturalHeight/h)
    const max=Math.max(4,native*1.62)
    return {w,h,fitW:Math.min(w,h*16/9),fitH:Math.min(h,w*9/16),native,max}
  }
  function paint(){
    const {w,h,fitW,fitH}=boxSize()
    x=clamp(x,Math.max(0,fitW*scale-w)*.5)
    y=clamp(y,Math.max(0,fitH*scale-h)*.5)
    photo.style.transform='translate3d('+x+'px,'+y+'px,0) scale('+scale+')'
    glass.dataset.zoomed=String(scale>1.01)
    zoom.textContent=scale>1.01?'适屏':'原大'
  }
  function enlarge(s,dx=0,dy=0){
    const next=Math.max(1,Math.min(boxSize().max,s))
    x=dx+(x-dx)*next/scale
    y=dy+(y-dy)*next/scale
    scale=next;paint()
  }
  function home(){scale=1;x=y=0;paint()}
  function press(dx=0,dy=0){if(scale>1.01)home();else enlarge(boxSize().native,dx,dy)}
  function mark(k){
    try{history.replaceState(null,'',location.pathname+location.search+(k?'#'+k:''))}catch{}
  }
  function choose(item){
    if(!item)return
    if(!box.open){
      lastFocus=document.activeElement
      box.showModal()
    }
    active=item
    const title=item.querySelector('b').textContent
    const key=item.dataset.key
    $('#plateTitle').textContent=photo.alt=title
    $('#location').textContent=item.dataset.city
    $('.counter').textContent=String(sequence.indexOf(item)+1).padStart(2,'0')+' / '+sequence.length
    $('#explanation').textContent=item.dataset.copy
    $('#visit').setAttribute('href',item.dataset.jump)
    $('#file').setAttribute('href',item.getAttribute('href'))
    photo.style.background='center / contain no-repeat url("'+item.querySelector('img').getAttribute('src')+'")'
    photo.src=item.getAttribute('href')
    home();mark(key)
  }
  function step(delta){
    const n=sequence.length
    choose(sequence[(sequence.indexOf(active)+n+delta)%n])
  }
  function clickPhoto(a,item){
    a.addEventListener('click',event=>{
      if(event.metaKey||event.shiftKey||event.altKey||event.ctrlKey)return
      event.preventDefault()
      if(!sequence.includes(item))filter('all')
      choose(item)
    })
  }
  plates.forEach(p=>clickPhoto(p,p))
  clickPhoto($('#hero'),$('#sg-brooch'))
  function filter(topic){
    for(const t of tabs)t.setAttribute('aria-pressed',String(t.dataset.pick===topic))
    for(const group of all('section[data-topic]'))group.hidden=topic!=='all'&&group.dataset.topic!==topic
    sequence=plates.filter(p=>!p.closest('[data-topic]').hidden)
  }
  tabs.forEach(b=>b.onclick=()=>{
    filter(b.dataset.pick)
    const nav=$('nav')
    const top=nav.getBoundingClientRect().top
    if(top<1||top>innerHeight*.48)nav.scrollIntoView({block:'start'})
    else if(b.dataset.pick!=='all')window.scrollBy(0,top)
  })
  $('#next').onclick=()=>step(1)
  $('#prev').onclick=()=>step(-1)
  zoom.onclick=()=>press()
  $('#close').onclick=()=>box.close()
  box.addEventListener('close',()=>{
    mark('');active=null;photo.removeAttribute('src');photo.style.background=''
    pointers.clear();anchor=null
    if(lastFocus?.isConnected)lastFocus.focus({preventScroll:true})
  })
  photo.onload=()=>{photo.style.background='';paint()}
  window.addEventListener('keydown',event=>{
    if(!box.open||event.metaKey||event.altKey||event.ctrlKey)return
    const action={ArrowRight:()=>step(1),ArrowLeft:()=>step(-1),'+':()=>enlarge(scale*1.34),
      '=':()=>enlarge(scale*1.34),'-':()=>enlarge(scale/1.34),'0':home,
      '1':()=>enlarge(boxSize().native)}[event.key]
    if(action){event.preventDefault();action()}
  })
  window.addEventListener('resize',()=>{if(box.open)home()})
  function relative(e){
    const b=glass.getBoundingClientRect()
    return [e.clientX-b.left-b.width*.5,e.clientY-b.top-b.height*.5]
  }
  glass.addEventListener('wheel',e=>{
    e.preventDefault()
    enlarge(scale*Math.exp(-e.deltaY*(e.deltaMode?.033:.0019)),...relative(e))
  },{passive:false})
  function fingers(){
    const [a,b=a]=Array.from(pointers.values())
    return [(a[0]+b[0])*.5,(a[1]+b[1])*.5,Math.hypot(a[0]-b[0],a[1]-b[1])]
  }
  glass.onpointerdown=e=>{
    if(e.button!==0||pointers.size>1)return
    glass.setPointerCapture(e.pointerId)
    pointers.set(e.pointerId,relative(e))
    anchor=fingers()
    incoming=pointers.size===1
  }
  glass.onpointermove=e=>{
    if(!pointers.has(e.pointerId))return
    pointers.set(e.pointerId,relative(e))
    const target=fingers(),dx=target[0]-anchor[0],dy=target[1]-anchor[1]
    if(incoming&&Math.hypot(dx,dy)<5)return
    incoming=false;x+=dx;y+=dy
    if(anchor[2]>1&&target[2]>1)enlarge(scale*target[2]/anchor[2],target[0],target[1])
    else paint()
    anchor=target
  }
  glass.onpointerup=glass.onpointercancel=glass.onlostpointercapture=e=>{
    if(!pointers.delete(e.pointerId))return
    if(incoming&&e.type==='pointerup')press(...relative(e))
    incoming=false;anchor=pointers.size?fingers():null
  }
  const target=plates.find(p=>p.dataset.key===location.hash.slice(1))
  if(target)choose(target)
})()
