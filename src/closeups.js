import specs from '../art/cinema/closeups.json' with {type:'json'}
import craftSpecs from '../art/cinema/craft.json' with {type:'json'}
import {icon} from './icons.js'
export const details=specs.map(e=>({...e,time:(e.frame-1)/24,ref:e.index===4?3:e.index===3?2:1}))
export const craftsmanship=craftSpecs.map(e=>({...e,craft:true,time:(e.frame-1)/24}))
const lanes=new Map()
for(const d of [...details,...craftsmanship]){
  const key=(d.scene||'song')+':'+d.index
  if(!lanes.has(key))lanes.set(key,[])
  lanes.get(key).push(d)
}
export const closeupsFor=state=>lanes.get(state.id+':'+state.index)||[]
export function detailAt(id,index,request){
  return closeupsFor({id,index}).find(e=>e.id===request)||null
}
export function sceneDetails(state){
  const $=id=>document.getElementById(id)
  const bar=$('detailBar'),list=closeupsFor(state)
  bar.hidden=!list.length
  if(bar.hidden){bar.textContent='';return}
  const current=state.detail,n=list.indexOf(current)
  const type=state.index===5?'辘轳':list[0].craft?'檐灯':state.index===4?'纸戏':state.index===3?'双龙':'彩塑'
  if(n<0){
    bar.innerHTML=`<button id="lookCloser" data-detail="${list[0].id}" title="${list.some(d=>d.hit)?'进入近景，也可轻点画中主体':'进入近景'}">${icon('zoom')}细看${type}<small>${list.length}</small></button>`
    return
  }
  const arrow=(delta,iconName,aria)=>`<button data-step="${delta}" aria-label="${aria}" title="${aria}">${icon(iconName)}</button>`
  bar.innerHTML=`
    <div class="selection">
      ${arrow(-1,'back','上一处近景')}
      <button id="detailMenu" aria-controls="detailChoices" aria-expanded="false" title="选择近景">
        <span aria-live="polite">${current.label}</span><small>${n+1} / ${list.length}</small>${icon('down')}
      </button>
      ${arrow(1,'next','下一处近景')}
      <i></i>
      <button data-detail="" title="退出近景（Esc）" aria-label="退出近景">${icon('close')}</button>
    </div>
    <div id="detailChoices" class="${list.length>5?'wider':''}" role="group" aria-label="可选近景" hidden>
      ${list.map(d=>`<button data-detail="${d.id}" aria-pressed="${d===current}">${d.label}</button>`).join('')}
    </div>`
}
export function detailMenu(open=false){
  const button=document.getElementById('detailMenu')
  const choices=document.getElementById('detailChoices')
  if(!button||!choices)return false
  const wasOpen=!choices.hidden
  open=open==='toggle'?!wasOpen:open
  choices.hidden=!open
  button.setAttribute('aria-expanded',String(open))
  return wasOpen
}
