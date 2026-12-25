// 首屏只依赖文本和封面。点击入场以后，三维引擎再接管场景。
import record from '../content/research/汴京鳌山考据.json' with {type:'json'}
import {icon,crest} from './icons.js'

const $=id=>document.getElementById(id)
const book=$('notebook'),front=$('opening'),status=$('status')
const params=new URLSearchParams(location.search)
const {chronicle:notes,notes:studies}=record
const sources={...record.sources,...record.supplements}
const studyMap=new Map(studies.map(n=>[n.id,n]))
const sourceLine=({source,section})=>{
  const name=sources[source].title
  if(source==='09'||source==='07')return source==='09'?'《东京梦华录》序':'柳永《迎新春》'
  if(source==='11')return name
  return name.replace('孟元老','')+'〈'+section+'〉'
}
const provenance=n=>[...new Set(n.evidence.map(e=>e.source))].map(key=>{
  const q=n.evidence.find(e=>e.source===key)
  return n.evidence.every(e=>e.source!==key||e.section===q.section)?sourceLine(q):sources[key].title.replace('孟元老','')
}).join('、')
const cite=q=>`<figure><blockquote>${q.text}</blockquote>
  <figcaption><a target="_blank" rel="noreferrer noopener" title="联网查看原书 · 新窗口" href="${sources[q.source].url}">${sourceLine(q)}${icon('link')}</a></figcaption></figure>`
const renderStudy=(k,n,chosen)=>{
  const s=studyMap.get(k)
  const extra=chosen===s?s.evidence:s.evidence.filter(q=>!n.evidence.some(e=>e.source===q.source&&e.text===q.text))
  return `<section id="study-${s.id}"><h3>${s.topic}　·　${s.kind}</h3>
    <p>${s.reading}</p>${extra.map(cite).join('')}<div class="limits"><p>${s.boundary}</p></div></section>`
}
const groups=[...new Set(notes.map(n=>n.group))]
const order=n=>String(n+1).padStart(2,'0')
const places=['signs','fingers','figures','dragons','paper','lift','lines','fork','reservoir','fork']
let visit,release,api,failed=false,pending=null,progressButton,reading=0,bookmark=0
const requested=new Promise(resolve=>{release=resolve})
const blocked=()=>!front.hidden||book.hasAttribute('open')||failed
const dim=()=>{
  $('view').inert=blocked()
  $('ui').inert=blocked()||document.body.classList.contains('clean')
  api?.pause(blocked())
}
function showFront(on){
  document.body.classList.toggle('atGate',on)
  front.hidden=!on
  dim()
}
function openBook(id,source=false){
  const linked=studyMap.get(id)
  const i=notes.findIndex(n=>n.id===(linked?.chapter||id))
  const showStudy=linked&&(source||linked.chapter!==id)
  renderPage(i<0?reading:i,!!(source||showStudy),showStudy?linked:null)
  if(!book.hasAttribute('open'))book.showModal()
  dim()
  $('noteList').querySelector('[aria-current="page"]')?.scrollIntoView?.({block:'nearest',inline:'nearest'})
  $('shutNotes').focus({preventScroll:true})
  if(source||showStudy){
    const target=showStudy?$('study-'+linked.id):$('leaf').querySelector('details')
    target?.scrollIntoView?.({block:'start'})
  }
}
function renderPage(i,source=false,linked=null){
  reading=i
  if(!source)bookmark=i
  const n=notes[i]
  visit=linked||n
  for(const button of book.querySelectorAll('[data-group]'))button.setAttribute('aria-pressed',String(button.dataset.group===n.group))
  const related=notes.filter(m=>m.group===n.group)
  $('noteList').innerHTML=related.map(m=>`<button data-note="${m.id}" aria-current="${m===n?'page':'false'}"><small>${order(notes.indexOf(m))}</small>${m.title}</button>`).join('')
  $('leaf').innerHTML=`
    <div class="leafKicker"><em>其${"一二三四"[groups.indexOf(n.group)]}</em><span>${n.spot}</span><small>${order(i)} / ${notes.length}</small></div>
    <h2>${n.title}</h2>
    <div class="storyLines">${n.body.map(line=>`<p>${line.replace(/“([^”]+)”/g,'<span class=excerpt>“$1”</span>')}</p>`).join('')}</div>
    <details class="folioSource" ${source?'open':''}>
    <summary>${icon('book')}原书<span>${provenance(n)}</span></summary>
    <div class="sourceReading">
    ${n.evidence.filter(q=>!linked?.evidence.some(e=>e.source===q.source&&e.text===q.text)).map(cite).join('')}
    ${n.studies.map(k=>renderStudy(k,n,linked)).join('')}
    </div></details>`
  $('leaf').scrollTop=0
  $('turnBack').disabled=i===0
  $('turnNext').disabled=i===notes.length-1
  $('noteVisit').innerHTML=visit.action+icon('next')
  $('noteVisit').hidden=failed
  $('noteVisit').disabled=!!pending
  const active=$('noteList').querySelector('[aria-current="page"]')
  if(book.hasAttribute('open'))active?.scrollIntoView?.({block:'nearest',inline:'nearest'})
}
book.innerHTML=`
  <div class="notebookTop"><div>${icon('book')} 汴京上元纪事</div><button id="shutNotes" aria-label="合上纪事" autofocus>${icon('close')}</button></div>
  <nav id="noteGroups" aria-label="纪事分篇">${groups.map(g=>`<button data-group="${g}">${g}</button>`).join('')}</nav>
  <div class="folios">
    <nav id="noteList" aria-label="本篇目录"></nav>
    <article id="leaf" tabindex="0" aria-live="polite"></article>
  </div>
  <div class="noteTurns"><button id="turnBack">${icon('back')} 上一页</button><button id="noteVisit" class="vermilion"></button><button id="turnNext">下一页 ${icon('next')}</button></div>`
$('shutNotes').onclick=()=>book.close()
$('turnBack').onclick=()=>{if(reading>0)renderPage(reading-1)}
$('turnNext').onclick=()=>{if(reading<notes.length-1)renderPage(reading+1)}
$('noteVisit').onclick=()=>{
  const {view,detail}=visit
  bookmark=Math.min(reading+1,notes.length-1)
  book.close()
  request({mode:'free',view,detail})
}
book.addEventListener('click',e=>{
  if(e.target===book){
    const {left,right,top,bottom}=book.getBoundingClientRect()
    if(e.clientX<left||e.clientX>right||e.clientY<top||e.clientY>bottom)book.close()
    return
  }
  const b=e.target.closest('button')
  if(b?.dataset.group)renderPage(notes.findIndex(n=>n.group===b.dataset.group))
  if(b?.dataset.note){
    renderPage(notes.findIndex(n=>n.id===b.dataset.note))
    if(e.detail===0)$('leaf').focus()
  }
})
book.addEventListener('keydown',e=>{
  if(e.ctrlKey||e.metaKey||e.altKey)return
  if(e.code==='ArrowLeft'||e.code==='ArrowRight'){
    e.preventDefault();e.stopPropagation()
    if(e.code==='ArrowLeft')$('turnBack').click()
    else $('turnNext').click()
  }
})
book.addEventListener('close',dim)
function progress(text){
  const label=progressButton?.querySelector('span')||$('loadLabel')
  if(label&&pending){
    label.textContent=text
    if(progressButton)progressButton.setAttribute('aria-label',text)
  }
}
function request(route){
  if(failed||pending)return
  if(api){
    showFront(false)
    api.enter(route)
    $('view').focus({preventScroll:true})
    return
  }
  pending=route
  if(route.mode==='direct')showFront(false)
  else{
    progressButton=$(route.mode==='water'?'enterWater':'enterFree')
    progressButton.setAttribute('aria-busy','true')
    progressButton.setAttribute('aria-live','polite')
    $('enterWater').disabled=$('enterFree').disabled=true
    $('readNotes').focus({preventScroll:true})
  }
  progress('读取场景')
  release(route)
}
function enter(api3d){
  api=api3d
  pending=null
  if(progressButton){
    progressButton.removeAttribute('aria-busy')
    progressButton.removeAttribute('aria-live')
    if(progressButton.id==='enterWater')progressButton.setAttribute('aria-label','循水寻源')
    else progressButton.removeAttribute('aria-label')
    progressButton=null
    $('enterFree').querySelector('span').textContent='入街观灯'
    $('enterWater').querySelector('span').textContent='循水寻源'
    $('enterWater').disabled=$('enterFree').disabled=false
  }
  showFront(false)
  if(book.hasAttribute('open'))$('noteVisit').disabled=false
  else if(!$('archive').hasAttribute('open'))$('view').focus({preventScroll:true})
}
function reopen(){
  if(!api||failed)return
  api.leave()
  showFront(true)
  front.scrollTop=0
  $('enterFree').focus({preventScroll:true})
}
function fail(reason){
  failed=true
  pending=null
  if($('noteVisit'))$('noteVisit').hidden=true
  if(reason){
    status.innerHTML='<div id="fallback"><h2>汴京鳌山</h2><p></p><button id="retry">重新载入</button><button id="readFallback">阅读《汴京上元纪事》</button></div>'
    status.querySelector('p').textContent=String(reason)
    $('retry').onclick=()=>location.reload()
    $('readFallback').onclick=()=>openBook()
  }
  $('journey').hidden=true
  document.body.classList.add('loading')
  showFront(false)
}
document.querySelector('.frontMark').innerHTML=crest+'上元灯录'
$('readNotes').innerHTML=icon('book')+'上元纪事'
$('enterFree').innerHTML+=icon('next')
$('enterWater').innerHTML=icon('water')+$('enterWater').innerHTML
$('enterFree').onclick=()=>request({mode:'free',view:0})
$('enterWater').onclick=()=>request({mode:'water',view:1})
$('readNotes').onclick=()=>openBook()
for(const b of front.querySelectorAll('[data-note]'))b.onclick=()=>openBook(b.dataset.note)
status.innerHTML=crest+'<p>汴京鳌山</p><small id="loadLabel"></small>'
window.lanternGate={requested,request,enter,reopen,fail,progress,blocked,openBook,resume:()=>openBook(notes[bookmark].id),fromView:i=>openBook(places[i])}
if(params.get('start')==='water')request({mode:'water',view:1})
else if(['view','detail','entry','walk','pair','clean'].some(k=>params.has(k))||params.get('tour')==='all'||params.get('start')==='free')request({mode:'direct',view:Number(params.get('view'))||0,detail:params.get('detail')})
else if(params.has('note'))openBook(params.get('note'),params.get('source')==='1')
