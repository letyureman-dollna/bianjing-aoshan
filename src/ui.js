import {sceneDetails} from './closeups.js'
import {icon,crest} from './icons.js'
import {chapters} from './chapters.js'
import {references} from './references.js'
import {url} from './data.js'
const $=s=>document.querySelector(s)
const btn=(id,i,t,label='',cl='')=>`<button type="button" id="${id}" class="${cl}" title="${t}" aria-label="${t}">${icon(i)}${label?'<span>'+label+'</span>':''}</button>`
export function setup(){
  $('#ui').innerHTML=`
    <header>
      <button id="logo" title="回到汴京鳌山" aria-label="汴京鳌山，回到全景">${crest}<b>上元灯录</b></button>
      <div class="tools">
        <button type="button" id="storyTrail" aria-label="读上元纪事">上元纪事</button>
        ${btn('history','book','查阅史料','史料')}
        <i></i>
        ${btn('audio','mute','开启音景')}
        ${btn('fullscreen','full','全屏')}
        ${btn('gear','settings','观景设置')}
      </div>
    </header>
    <nav id="detailBar" aria-label="造像、灯彩与百戏近景" hidden></nav>
    <div id="pins" aria-hidden="true"></div>
    <div class="lower">
      <div class="writing">
        <div class="date"><span id="place"></span></div>
        <div class="headline"><h1 id="headline"></h1><span id="seal"></span></div>
        <button id="caption" title="查看本景依据"><span></span>${icon('link')}</button>
      </div>
      <div id="viewArea">
        <div class="interact" hidden>
          <button id="againWater" title="以四分之一速度重演倾水">重看倾水</button>
          <span id="cycleText"></span>
          <input type="range" min="0" max="1" value="0" step="0.001" id="progress" aria-label="手动调节演示进度">
          <button id="pace" title="切换演示速度" aria-label="切换演示速度">1×</button>
        </div>
        <nav aria-label="观看位置" id="views"></nav>
      </div>
      <div class="transport">
        ${btn('relight','relight','重新点灯','重燃')}
        ${btn('tour','auto','开启自动巡游','巡游')}
        ${btn('play','pause','暂停演示','','round')}
      </div>
    </div>
    <div id="sideTools">
      ${btn('walkLens','link','进入局部机位','看近景')}
      ${btn('stroll','walk','步行观灯（G）')}
      ${btn('walkPlay','pause','暂停演示')}
      ${btn('recenter','reset','回到当前机位')}
      ${btn('snap','camera','保存无界面画面 · 每像素取样 16 次')}
      ${btn('clean','hide','隐藏界面')}
    </div>
    <section id="walkUI" aria-label="步行观灯" hidden>
      <div id="walkStick" role="group" aria-label="拖动圆盘控制行走方向" title="拖动圆盘行走">
        <svg viewBox="0 0 100 100" fill="none" stroke="currentColor" stroke-width="1.7" aria-hidden="true"><path d="M44 15l6-6 6 6M44 85l6 6 6-6M15 44l-6 6 6 6M85 44l6 6-6 6"/></svg><span id="walkGrip"></span>
      </div>
      <div id="walkRoute">
        <div id="walkStatus">
          <span id="walkHint"><span>W A S D 或推圆盘行走　</span>拖动转身　点地名移步</span>
          <span id="walkNote" aria-live="polite"></span>
          <button id="stopWalk" hidden>停步</button>
          <button id="skipWalk" hidden>直接到达 ${icon('next')}</button>
        </div>
        <nav id="walkStops" aria-label="步行目的地"></nav>
      </div>
      ${btn('leaveWalk','back','退出步行，回到全景（Esc）','退出步行')}
    </section>
    <section id="prefs" hidden>
      <div class="row"><strong>观景设置</strong>${btn('closeGear','close','关闭设置')}</div>
      <div class="starts reentry"><button id="storyAgain">${icon('back')} 再读序章</button><button id="seekWater">${icon('water')} 循水寻源</button></div>
      <p>画质</p>
      <div class="choice" id="quality"><button data-quality="fast">流畅</button><button data-quality="auto">自适应</button><button data-quality="fine">精细</button></div>
      <div class="row levels"><label for="light">灯火亮度</label><output id="lightValue">100%</output></div>
      <input id="light" type="range" min="10" max="145" value="100" aria-label="灯火亮度">
      <p>操作</p>
      <div class="keys"><span>进入局部</span><span>轻点主体</span><span>操作辘轳与拨叉</span><span>拖动轮缘或摇柄</span><span>旋转视角</span><span>拖动</span><span>推近或拉远</span><span>滚轮或双指</span><span>切换机位</span><span>←　→</span><span>播放或暂停</span><span>空格</span><span>隐藏或显示界面</span><span>H</span></div>
      <button id="walkLaunch" hidden>${icon('walk')} 步行观灯 <span>G</span></button>
      <div class="starts"><button id="homeCam">${icon('reset')} 回到全景</button><button id="guideAll" title="从三门看向山后与檐下，约 1 分钟">${icon('auto')} 鳌山导览</button></div>
    </section>
  `
  $('#archive').innerHTML=`<div class="dockTop"><div>${crest}灯山小考</div>${btn('closeBook','close','合上史料')}</div><div id="reading"></div>`
  $('#reveal').innerHTML=icon('show')
  $('#reveal').title='显示界面'
  document.querySelector('body').classList.add('loading')
}
function callout(el,graphic,label){
  const button=$(el)
  if(button.title===label)return
  const s=button.querySelector('span')
  button.title=label;button.setAttribute('aria-label',label)
  button.innerHTML=icon(graphic)+(s?s.outerHTML:'')
}
export function setHUD(a){
  const chapter=chapters[a.id]
  const view=a.detail||chapter.views[a.index]
  sceneDetails(a)
  $('#place').textContent=chapter.place
  $('#headline').textContent=view.title
  if(a.detail)$('#place').textContent+=a.detail.craft?(a.index===5?'　水工近观':'　檐灯近观'):a.detail.side?'　'+a.detail.side:a.index===3?'　双龙近观':a.index===4?'　百戏近观':'　造像近观'
  $('#seal').textContent=chapter.ink
  $('#caption span').textContent=view.caption
  const compact=a.id==='song'?['全景','文殊','普贤','双龙','百戏','辘轳','水路','倾桶','木柜','拨叉']:null
  $('#views').classList.toggle('dense',!!compact)
  $('#views').innerHTML=chapter.views.map((v,i)=>{
    const text=compact?`<span class="longLabel">${v.label}</span><span class="shortLabel">${compact[i]}</span>`:v.label
    return `<button data-view="${i}" aria-label="${v.title}" title="${v.label}" aria-pressed="${a.index===i}"><span class="part"></span>${text}</button>`
  }).join('')
  $('#views').style.setProperty('--count',chapter.views.length)
  $('.interact').hidden=!view.control
  $('#againWater').hidden=a.index<7
  $('#progress').setAttribute('aria-label','拖动提水和放水过程')
  $('#walkLaunch').hidden=false
  $('#pins').innerHTML=(view.notes||[]).map(([title,,dx,dy])=>`<div class="pin ${dx<0?'west':''} ${dy<0?'up':''}"><b></b><span>${title}</span></div>`).join('')
  setButtons(a)
}
export function setButtons(a){
  callout('#play',a.play?'pause':'play',a.play?'暂停演示':'继续演示')
  callout('#walkPlay',a.play?'pause':'play',a.play?'暂停演示':'继续演示')
  callout('#tour','auto',a.tour?'停止自动巡游':'开启自动巡游')
  $('#tour').setAttribute('aria-pressed',!!a.tour)
  $('#tour span').textContent=a.tour?'停游':'巡游'
  callout('#audio',a.sound?'sound':'mute',a.sound?'关闭音景':'开启音景')
  callout('#fullscreen',document.fullscreenElement?'small':'full',document.fullscreenElement?'退出全屏':'全屏')
  $('#pace').textContent=a.speed+'×'
  for(const b of document.querySelectorAll('[data-quality]'))b.setAttribute('aria-pressed',a.quality===b.dataset.quality)
}
let timeout=0
export function message(msg){
  const el=$('#message')
  if(!msg){el.hidden=true;return}
  el.textContent=msg;el.hidden=false
  clearTimeout(timeout);timeout=setTimeout(()=>el.hidden=true,2500)
}
export function reading(a,entry){
  const chapter=chapters[a.id],current=chapter.views[a.index]
  const focus=entry??current.ref
  const items=chapter.entries.map((v,i)=>[...v,i]).sort((a,b)=>(b.at(-1)===focus)-(a.at(-1)===focus))
  $('#reading').innerHTML=`
    <small>${chapter.place}</small>
    <h2>${chapter.nav}</h2><p class="lede">${chapter.description}</p>
    <button id="fullNotes">${icon('book')} 上元纪事 · 十八节 ${icon('next')}</button>
    ${items.map(([tag,t,q,txt,label,k,i])=>`<section><div class="sourceHead"><em>${tag}</em><h3>${t}</h3></div>
      ${q?`<blockquote>${q}</blockquote>`:''}
      <p>${txt}</p>
      <a href="${references[k]}" target="_blank" rel="noopener noreferrer">${label}${icon('link')}</a>
    </section>`).join('')}
    <div class="editions"><h3>关于本作</h3><p>古籍中有明确文字的内容标为“载述”。同类图像、后出文献与现代转引标为“参照”。补足结构与动作的设想标为“推演”。瓦当、斗拱、灯笼的尺寸与纹样由本作设计。御街的长度和人群的密度为观赏作了调整。</p>
    <p>三维场景由 Blender 与 Three.js 制作。木象与表面纹理取材于 Poly Haven，月面取自 NASA 科学可视化工作室，织锦与团花为本作生成的纹理。史料链接联网后可查阅。</p>
    <button id="returnView">合卷观灯 ${icon('next')}</button></div>`
  $('#reading').scrollTop=0
  $('#fullNotes').onclick=()=>{
    $('#archive').close()
    window.lanternGate.fromView(a.index)
  }
  $('#returnView').onclick=()=>$('#archive').close()
  $('#prefs').hidden=true
  $('#archive').showModal()
  $('#reading').scrollTop=0
}
export function cover(loading,id){
  document.body.classList.toggle('loading',loading)
  document.body.dataset.ready=loading?'false':'true'
}
export function lost(id,err){
  const reason=String(err)
  ;(window.faults??=[]).push(reason)
  console.error(err)
  const root=$('#status')
  root.style.backgroundImage=`linear-gradient(0deg,rgba(5,9,13,.89),transparent 71%),url("${url('stills/'+id+'.webp')}")`
  root.innerHTML=`<div id="fallback"><h2>${chapters[id].nav}</h2><p>当前显示离线渲染图。三维模式需要启用 WebGL 2 和硬件加速。</p><button id="retry">重新载入三维场景</button><button id="readFallback">查看史料</button><details><summary>技术信息</summary><code></code></details></div>`
  $('#fallback code').textContent=reason.slice(0,800)
  $('#retry').onclick=()=>location.reload()
  $('#readFallback').onclick=()=>window.lanternGate.openBook()
  window.lanternGate.fail()
  document.body.classList.add('loading')
}
