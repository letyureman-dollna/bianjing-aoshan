(()=>{
  const $=s=>document.querySelector(s)
  const all=s=>Array.from(document.querySelectorAll(s))
  const index=$('#index'),topics=all('article'),find=$('#search'),links=all('.toc')
  const map=/*LOOKUP*/{}
  const searchable=s=>Array.from(s.normalize('NFKC').toLowerCase().replace(/[\s\p{P}]/gu,''),c=>map[c]??c).join('')
  const full=topics.map(a=>searchable(a.textContent))
  const query=()=>{
    const parts=find.value.trim().split(/\s+/).map(searchable)
    let n=0
    links.forEach((a,k)=>{
      a.hidden=!parts.every(s=>full[k].includes(s))
      if(!a.hidden)n++
    })
    all('.contents section').forEach(el=>el.hidden=!el.querySelector('a:not([hidden])'))
    $('#found').textContent=n?n+' 个专题':'未找到，请换关键词。'
  }
  find.addEventListener('input',query)
  find.addEventListener('keydown',e=>{
    if(e.key==='Enter')links.find(a=>!a.hidden)?.click()
  })
  $('#night').onclick=e=>{
    const night=document.body.classList.toggle('dark')
    e.currentTarget.textContent=night?'日读':'夜读'
    e.currentTarget.setAttribute('aria-pressed',String(night))
  }
  const topLabel=$('#current')
  let ticker=0
  function current(){
    ticker=0
    const a=topics.findLast(el=>el.getBoundingClientRect().top<innerHeight*.33)
    topLabel.textContent=a?a.querySelector('h2').textContent:index.getBoundingClientRect().top<innerHeight*.39?'图版目录':'史料核查'
  }
  window.addEventListener('scroll',()=>ticker||=requestAnimationFrame(current),{passive:true})
  window.addEventListener('resize',current)
  current()
  const dlg=$('#plate'),big=$('#large'),caption=$('#legend'),photos=all('.enlarge img')
  let cursor=0
  function zoom(active){
    dlg.classList.toggle('zoom',active)
    $('#zoom').textContent=active?'适屏':'原大'
    const area=dlg.querySelector('.wrap')
    requestAnimationFrame(()=>{
      area.scrollLeft=active?(area.scrollWidth-area.clientWidth)*.5:0
      area.scrollTop=active?(area.scrollHeight-area.clientHeight)*.5:0
    })
  }
  function photo(i){
    cursor=(i+photos.length)%photos.length
    const item=photos[cursor]
    big.src=item.src;big.alt=item.alt
    caption.textContent=item.alt
    if(!dlg.open)dlg.showModal()
    zoom(false)
  }
  photos.forEach((im,i)=>im.parentElement.onclick=()=>photo(i))
  $('#prev').onclick=()=>photo(cursor-1)
  $('#next').onclick=()=>photo(cursor+1)
  $('#zoom').onclick=big.onclick=()=>zoom(!dlg.classList.contains('zoom'))
  $('#done').onclick=()=>dlg.close()
  dlg.addEventListener('keydown',e=>{
    if(!dlg.classList.contains('zoom')&&['ArrowLeft','ArrowRight'].includes(e.key)){
      e.preventDefault()
      photo(cursor+(e.key==='ArrowLeft'?-1:1))
    }
  })
  dlg.addEventListener('close',()=>big.removeAttribute('src'))
})()

