import {strict as assert} from 'node:assert'
import {Vector3} from 'three'
import {cycle} from '../src/mechanics.js'
import {details} from '../src/closeups.js'
const $=s=>document.querySelector(s)
export async function lenses({A,click,snapshot,advance,expect,options,ready,slide,W,H}){
  const S=A.state
  assert.equal(S.id,'song')
  if(S.play)click('#play')
  if(options.has('detail')){
    const item=options.get('detail')
    expect(S.detail?.id===item,'直达 '+item)
  }
  const pointer=pt=>{
    for(const type of ['pointerdown','pointerup']){
      const evt=new window.Event(type,{bubbles:true,cancelable:true})
      Object.assign(evt,{clientX:(pt.x+1)*W/2,clientY:(1-pt.y)*H/2,button:0,pointerId:1,isPrimary:true,pointerType:'mouse',buttons:type==='pointerdown'?1:0})
      $('#view').dispatchEvent(evt)
    }
  }
  const key=code=>document.body.dispatchEvent(Object.assign(new window.Event('keydown',{bubbles:true,cancelable:true}),{code}))
  for(const v of options.has('dragons')?[3]:[1,2,3,4]){
    const list=details.filter(k=>k.index===v)
    click('[data-view="'+v+'"]')
    assert(!$('#detailBar').hidden&&!S.detail)
    click('#lookCloser')
    expect(A.view().id===list[0].id,'主机位 '+v+' 进入局部')
    click('#detailMenu')
    assert.equal($('#detailChoices').children.length,list.length)
    assert(!$('#detailChoices').hidden)
    key('Escape')
    expect($('#detailChoices').hidden&&!!S.detail,'退出选择器时保留机位 '+v)
    for(const [i,d] of list.entries()){
      click('#detailMenu')
      click('[data-detail="'+d.id+'"]')
      assert.equal(A.view().id,d.id)
      assert.equal($('#headline').textContent,d.title)
      assert.equal($('#caption span').textContent,d.caption)
      assert.equal($('.interact').hidden,!d.control)
      assert.equal($('#detailBar [aria-pressed="true"]').textContent,d.label)
      const co=JSON.stringify([A.camera.position.toArray(),A.controls.target.toArray()])
      click('#recenter')
      A.resize(true)
      assert.equal(A.view().id,d.id)
      assert.equal(JSON.stringify([A.camera.position.toArray(),A.controls.target.toArray()]),co)
      const t=A.u.clock.value
      assert(Math.abs(t-(d.frame-1)/24)<1e-4)
      if(d.control){
        slide(.646)
        assert(!S.play&&Math.abs(cycle(A.u.clock.value).t-.646*16)<.01)
        slide(cycle(t).t/16)
      }
      await snapshot(d.id,Number(options.get('warm')||5))
      click('#detailBar [data-step="1"]')
      assert.equal(S.detail.id,list[(i+1)%list.length].id)
      key('ArrowLeft')
      assert.equal(S.detail.id,d.id)
    }
    expect(true,list.length+' 个角度的展签、焦点、翻看、回中与尺寸变化')
    click('#detailBar [data-detail=""]')
    A.draw(0)
    assert(!S.detail&&$('#lookCloser'))
    const pick=list[0]
    const pt=new Vector3(...pick.look).project(A.camera)
    pointer(pt)
    expect(S.detail?.id===pick.id,'轻点模型进入 '+pick.label)
    key('Escape')
    assert(!S.detail)
  }
  if(options.has('dragons'))return
  click('[data-view="2"]');click('#lookCloser')
  const closeId=S.detail.id
  click('#tour')
  expect(S.tour&&S.play&&S.detail?.id===closeId,'从所选近景开始巡游')
  click('#tour')
  expect(!S.tour&&S.detail?.id===closeId,'停止巡游仍停在同一近景')
  click('#clean');expect(S.clean&&!!S.detail,'隐藏界面时留在近景')
  click('#reveal');assert(!S.clean)
  click('#stroll');expect(S.walk&&!S.detail,'步行前离开特写')
  click('#leaveWalk')
  click('[data-view="6"]')
  expect(!A.model.registry.SleeveWind_0.visible&&!A.model.registry.Paper_0.visible,'水路剖视中袖带和纸人同步隐去')
  click('[data-view="4"]')
  click('#lookCloser')
  expect(!$('#alternate')&&!$('#chapters')&&S.detail?.index===4,'纸人仅留本景近观')
  click('#logo');await ready('song')
  expect(!S.detail&&S.index===0&&!S.walk&&A.mounted.join(',')==='song','近景可返回汴京全景')
  await snapshot('return-song',2)
}
