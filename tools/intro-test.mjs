import {strict as assert} from 'node:assert'
import records from '../content/research/汴京鳌山考据.json' with {type:'json'}

export async function introTest({A,document,advance,click,slide,snapshot,expect,report}){
  const $=id=>document.getElementById(id)
  const go=()=>click('#waterNext')
  const check=(i,view)=>assert.equal(A.state.index,view,'水戏第 '+i+' 步')
  expect($('opening').hidden&&!$('journey').hidden,'进入水戏，收起序章')
  for(const [i,index] of [1,5,9,8,6,1].entries()){
    check(i+1,index)
    assert.equal($('journey').dataset.stage,String(i+1))
    if(index===5||index===9){
      const x=A.u.clock.value
      assert($('waterNext').disabled)
      slide(550,'waterPart')
      assert(A.u.clock.value>x&&$('waterNext').disabled)
      slide(0,'waterPart')
      assert(Math.abs(A.u.clock.value-x)<1e-6)
      slide(1000,'waterPart')
      expect(!$('waterNext').disabled&&Math.abs(A.u.clock.value-(index===5?1.84:3.112))<1e-6,'操作'+(index===5?'辘轳':'拨叉')+'可逆且到位')
    }
    if(index===8){
      advance(13,100)
      expect(A.u.clock.value>3.32&&A.u.clock.value<3.98,'木柜近景缓放入水')
      click('#waterReplay');assert.equal(A.u.clock.value,3.112)
      advance(12,100)
    }
    click('#waterRead')
    const original=A.u.clock.value
    advance(3)
    assert($('notebook').hasAttribute('open')&&$('leaf').querySelector('details').hasAttribute('open')&&$('leaf').querySelector('blockquote')&&original===A.u.clock.value)
    click('#shutNotes')
    if(i===5){
      click('#waterReplay')
      expect($('notebook').hasAttribute('open')&&$('leaf').querySelector('h2').textContent===records.chronicle.find(n=>n.id==='signal').title,'水戏直达尾声')
      click('#turnNext')
      assert($('leaf').textContent.includes('火树银花合'))
      click('#shutNotes')
    }
    await snapshot('journey-'+(i+1),1)
    go()
  }
  expect($('journey').hidden&&A.state.index===0&&A.state.play,'寻源完成，可回到御街')
  click('#gear');click('#storyAgain')
  const previous=A.debug()[0]
  advance(4)
  expect(!$('opening').hidden&&previous===A.debug()[0],'再读序章时三维停绘')
  click('#readNotes')
  click('[data-group="灯山初起"]')
  for(const [i,n] of records.chronicle.entries()){
    if(i)click('#turnNext')
    assert.equal($('leaf').querySelector('h2').textContent,n.title)
    assert.equal($('leaf').querySelectorAll('.sourceReading > figure > blockquote').length,n.evidence.length)
    assert(!$('leaf').querySelector('details').hasAttribute('open'))
    assert.deepEqual([...$('leaf').querySelectorAll('.storyLines p')].map(p=>p.textContent),n.body)
    assert.equal($('noteVisit').textContent.trim(),n.action)
  }
  report.handbook=records.chronicle.length
  click('[data-group="宣德楼前"]');click('[data-note="dragons"]');click('#noteVisit')
  expect(A.state.index===3&&A.state.detail?.id==='dragon-pair','纪事可直达双龙近景')
  click('#storyTrail')
  expect($('leaf').querySelector('h2').textContent===records.chronicle[records.chronicle.findIndex(n=>n.id==='dragons')+1].title,'看过双龙接读下一章')
  click('#shutNotes')
  click('#history');click('#fullNotes')
  expect($('leaf').textContent.includes('雙龍飛走')&&!$('archive').hasAttribute('open'),'展签可转入对应纪事')
  click('#shutNotes');click('#gear');click('#seekWater');click('#waterExit')
  expect($('journey').hidden&&A.state.index===0,'设置可重进，中途可退出')
}
