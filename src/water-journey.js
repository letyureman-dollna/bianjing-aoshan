import {icon} from './icons.js'
import {cycle} from './mechanics.js'

// 每一步都使用现场的机位、关节和水量时钟，滑杆与三维拾取共享同一段行程。
const path=[
  {view:1,time:15.38,note:'fingers',title:'指间五道水',text:'孟元老记文殊、普贤，“各于手指出水五道，其手摇动”。沿着水流往回找，先到灯山背后。',next:'绕到山后'},
  {view:5,time:.83,note:'lift',title:'辘轳绞水',text:'“用辘轳绞水上灯山尖高处。”逆时针转动轮缘，或向右推滑杆，把水提上去。',drive:'lift',label:'转动辘轳',finish:'水桶升到顶端。演示中的木托接住桶侧的短轴，桶身便可以绕轴倾转。',next:'移到桶边'},
  {view:9,time:1.854,note:'fork',title:'翻桶入槽',text:'书中从绞水写到贮水。这里试用拨叉把桶翻过来。向下扳动左侧红柄，或向右推滑杆。',drive:'fork',label:'扳动摇柄',finish:'拨叉带动桶身倾斜，水越过桶沿，顺着木槽流进柜里。',next:'沿槽看水',hypothesis:true},
  {view:8,time:3.112,note:'reservoir',title:'山顶的木柜',text:'“用木柜贮之，逐时放下。”有了木柜，水可以一点点往上提，蓄足后再放下去。',next:'看水路',hypothesis:true},
  {view:6,time:4.05,note:'lines',title:'从木柜到指尖',text:'木柜在高处，两尊造像分列左右。图中两道蓝线，是从这三处位置推想的一条配水路线。',next:'回到山前',hypothesis:true},
  {view:1,time:4.33,note:'fingers',title:'如瀑布状',text:'提水，蓄水，放水。到了御街上，人们看到的是两只摇动的手，和指间落下的十道水。',next:'回御街观灯'}
]
const $=id=>document.getElementById(id)
const clamp=x=>Math.min(1,Math.max(0,x))
const inverse=x=>.5-Math.sin(Math.asin(1-2*clamp(x))/3)
const low=cycle(path[1].time).lift
const timeAt=(drive,part)=>drive==='fork'?1.854+1.258*inverse(part):.15+5.69*inverse(low+part*(1-low))-4
const partAt=(drive,time)=>drive==='fork'?cycle(time).pour:clamp((cycle(time).lift-low)/(1-low))
export function waterJourney(api){
  const box=$('journey')
  let index=-1,done=false
  const active=()=>index>=0
  const current=()=>path[index]
  box.innerHTML=`
    <div class="waterTop">
      <div class="waterMark">${icon('water')} 循水寻源 <span id="waterCount"></span><i>${path.map(()=>'<b></b>').join('')}</i></div>
      <button id="waterExit" title="退出循水寻源（Esc）">退出引导 ${icon('close')}</button>
    </div>
    <div class="waterBottom">
      <div class="waterWords" aria-live="polite">
        <div><h2 id="waterTitle"></h2><span id="waterTag"></span></div><p id="waterPrompt"></p>
      </div>
      <div class="waterControl">
        <div id="waterInput"><label id="waterLabel" for="waterPart"></label>
          <input type="range" id="waterPart" min="0" max="1000" step="1" value="0">
          <output id="waterValue" for="waterPart"></output>
        </div>
        <div class="waterChoices">
          <button id="waterBack" title="上一步" aria-label="上一步">${icon('back')}</button>
          <button id="waterRead">${icon('book')} 读原文</button>
          <button id="waterReplay">${icon('reset')} 重看</button>
          <button id="waterNext" class="vermilion"></button>
        </div>
      </div>
    </div>`
  function update(value){
    const d=current()
    const last=done
    done=value>=.9999
    $('waterNext').disabled=!done
    if(d.drive){
      const pct=done?100:Math.floor(value*100)
      $('waterPart').value=String(Math.round(value*1000))
      $('waterPart').style.setProperty('--value',value*100+'%')
      $('waterValue').textContent=pct+'%'
      $('waterPart').setAttribute('aria-valuetext',d.label+' '+pct+'%')
    }
    const prompt=done&&d.finish?d.finish:d.text
    if($('waterPrompt').textContent!==prompt)$('waterPrompt').textContent=prompt
    if(done&&!last&&d.drive)api.chime()
  }
  function step(i){
    index=i
    const d=current()
    box.hidden=false
    document.body.classList.add('seeking')
    box.dataset.stage=String(index+1)
    $('waterCount').textContent=String(i+1).padStart(2,'0')+' / 0'+path.length
    box.querySelectorAll('.waterMark b').forEach((b,k)=>b.classList.toggle('lit',k<=i))
    $('waterTitle').textContent=d.title
    $('waterTag').textContent=['文殊前','辘轳旁','翻桶推演','木柜边','水路推演','御街上'][i]
    $('waterInput').hidden=!d.drive
    $('waterLabel').textContent=d.label||''
    $('waterBack').hidden=!i
    $('waterReplay').hidden=i!==3&&i!==5
    $('waterReplay').innerHTML=i===5?icon('book')+' 三鼓收灯':icon('reset')+' 重看'
    $('waterNext').innerHTML=d.next+icon('next')
    done=false
    update(d.drive?0:1)
    api.stage(d.view,d.time,i===0||i===5)
    if(!document.getElementById('opening').hidden)return
    $(d.drive?'waterPart':'waterNext').focus({preventScroll:true})
  }
  function hide(){
    if(!active())return
    index=-1
    box.hidden=true
    document.body.classList.remove('seeking')
  }
  function exit(){hide();api.free()}
  function setPart(value){
    const part=clamp(value)
    update(part)
    api.seek(timeAt(current().drive,part))
  }
  $('waterExit').onclick=exit
  $('waterNext').onclick=()=>{
    if(!active()||!done)return
    if(index+1===path.length)exit()
    else step(index+1)
  }
  $('waterRead').onclick=()=>api.read(current().note,true)
  $('waterBack').onclick=()=>{if(index>0)step(index-1)}
  $('waterPart').oninput=e=>{if(current()?.drive)setPart(Number(e.target.value)/1000)}
  $('waterReplay').onclick=()=>index===5?api.read('signal'):api.seek(3.112)
  return {
    start:()=>step(0),active,hide,exit,
    get drive(){return current()?.drive},
    get minLift(){return active()?low:0},
    seek(time){if(current()?.drive)setPart(partAt(current().drive,time))},
    advance(time,dt){
      if(index!==3||time>=3.98)return time
      return Math.min(time+dt*.24,3.98)
    }
  }
}
