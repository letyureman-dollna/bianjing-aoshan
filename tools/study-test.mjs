// 模拟媒体的同步和异步事件，另由 check-pairs.py 对影片逐帧解码。
import {strict as assert} from 'node:assert'
import {atPair,pairs,pairFps} from '../src/paired.js'
import {readFileSync,statSync} from 'node:fs'
import {fileURLToPath} from 'node:url'
export function checkStudy(page,preview=false){
  const {run,$,all,fire,window,location,document}=page
  const player=$('#movie'),seek=$('#seek')
  let timer=0,time=0,pending=new Map(),onHold=false
  const mediaEvent=k=>player.dispatchEvent(fire(player,k))
  const timeSeek=()=>{player.seeking=false;mediaEvent('seeked');mediaEvent('timeupdate')}
  Object.assign(player,{paused:true,loop:false,readyState:0,seeking:false,ended:false,videoWidth:3840,videoHeight:1080,
    play(){this.paused=false;this.ended=false;mediaEvent('play');return Promise.resolve()},
    pause(){if(!this.paused){this.paused=true;mediaEvent('pause')}},
    load(){time=0;this.readyState=1;this.paused=true;this.ended=false;this.seeking=false;mediaEvent('loadedmetadata')},
    requestVideoFrameCallback(fn){timer+=1;pending.set(timer,fn);return timer},
    cancelVideoFrameCallback(n){pending.delete(n)}
  })
  Object.defineProperty(player,'currentTime',{get(){return time},set(x){assert(Number.isFinite(x)&&x>=0);time=x;this.seeking=true;if(!onHold)timeSeek()}})
  const step=f=>{
    time=f/pairFps
    const list=Array.from(pending.values())
    pending.clear()
    assert(list.length===1)
    list.forEach(fn=>fn(Date.now(),{mediaTime:time}))
  }
  const meta=JSON.parse($('#experiment').textContent)
  const {groups,fps}=meta
  assert.equal(fps,pairFps)
  const truth=JSON.parse(readFileSync('data/assets/studies.json','utf8'))
  assert.equal(groups.length,2)
  const stats={groups:0,frames:0,marks:0,links:0,curves:0,media:0}
  let first=true
  function check(g,f){
    assert.equal(Number(seek.value),f)
    const row=g.ticks[f]
    assert.equal($('#count').textContent,String(f+1).padStart(3,'0')+' / '+g.frames+' 帧')
    for(let i=0;i<3;i++){
      const text=$('#metric'+i+' strong').textContent
      assert.equal(Number(text.replaceAll(',','')),row[i+2],text)
    }
    for(let i=0;i<2;i++){
      const u=new URL($(i===0?'#openLeft':'#openRight').getAttribute('href'),location.href)
      assert(fileURLToPath(u).endsWith('/上元灯录.html'))
      const x=atPair(g.key,f,i)
      assert.equal(u.searchParams.get('scene'),x.id)
      assert.equal(Number(u.searchParams.get('view')),x.view)
      assert.equal(u.searchParams.get('pair'),g.key)
      assert.equal(Number(u.searchParams.get('frame')),f)
      assert.equal(Number(u.searchParams.get('side')),i)
    }
  }
  run()
  assert.deepEqual(meta.lifting,truth.lifting)
  const numeric=k=>Number($('#'+k).textContent.replaceAll(',',''))
  const values=()=>['kg','metres','joules','watts'].map(numeric)
  assert.deepEqual(values(),[489.485,22.581,108430.51,6776.91])
  assert.equal($('#workLine').getAttribute('d').split('L').length,101)
  $('[data-factor="50"]').click()
  assert.equal(numeric('watts'),423.56)
  assert($('#finding').textContent.includes('1／16'))
  $('[data-factor="30"]').click()
  assert.deepEqual(values(),[13.216,6.774,878.29,54.89])
  $('#period').value='160';$('#period').oninput()
  assert.equal(numeric('watts'),5.49)
  $('#scale').value='10';$('#scale').oninput()
  assert.deepEqual(values(),[.489,2.258,10.84,.07])
  let checks=0
  for(const t of [16,32,91,160]){
    $('#period').value=String(t);$('#period').oninput()
    for(let n=10;n<=100;n++){
      $('#scale').value=String(n);$('#scale').oninput()
      const {volume,rise,g,rho}=truth.lifting
      assert(Math.abs(numeric('watts')-volume*rise*g*rho*(n/100)**4/t)<.00501)
      checks++
    }
  }
  $('#restore').click()
  assert.deepEqual(values(),[489.485,22.581,108430.51,6776.91])
  stats.powerReadings=checks
  for(let j=0;j<groups.length;j++){
    const g=groups[j]
    assert.equal(g.frames,pairs[g.key].frames)
    assert.deepEqual(g.ticks,truth.groups[j].ticks)
    assert.deepEqual(g.marks,truth.groups[j].marks)
    if(first){check(g,0);first=false}
    $('[data-group="'+g.key+'"]').click()
    assert.equal($('#title').textContent,g.title)
    assert.equal(all('article:not([hidden])').length,1)
    assert.equal($('article:not([hidden])').dataset.copy,g.key)
    assert.equal(Number(seek.max),g.frames-1)
    assert.equal(player.getAttribute('src'),g.video)
    assert.equal(player.getAttribute('poster'),g.poster)
    if(!preview)for(const path of [g.video,g.poster]){
      assert(statSync(fileURLToPath(new URL(path,location.href))).isFile())
      stats.media++
    }
    for(const path of all('.curve')){
      const d=path.getAttribute('d')
      assert.equal(d.split('L').length,g.frames)
      assert(!d.includes('NaN')&&!d.includes('Infinity'))
      stats.curves++
    }
    for(const m of ['left','right','both']){
      $('[data-mode="'+m+'"]').click()
      assert.equal($('#player').dataset.modeName,m)
      assert.equal(all('.modes [aria-pressed="true"]').length,1)
    }
    const marks=all('#marks button')
    assert.equal(marks.length,g.marks.length)
    for(const [i,b] of marks.entries()){
      b.click()
      check(g,g.marks[i][0])
      assert.equal(b.getAttribute('aria-pressed'),'true')
      assert.equal(Math.floor(time*fps),g.marks[i][0])
      stats.marks++
    }
    seek.value='14';seek.oninput()
    $('#next').click();check(g,15)
    $('#prev').click();check(g,14)
    window.dispatchEvent(fire(window,'keydown',{key:'ArrowRight',shiftKey:true}));check(g,38)
    window.dispatchEvent(fire(window,'keydown',{key:'ArrowLeft'}));check(g,37)
    $('#loop').click();assert.equal(player.loop,true);$('#loop').click();assert(!player.loop)
    for(const r of [.5,.25,1.5,1]){$('#rate').click();assert.equal(player.playbackRate,r)}
    onHold=true
    for(const idx of [1,2,59,26,43]){seek.value=String(idx);seek.oninput()}
    check(g,43)
    onHold=false
    timeSeek();check(g,43)
    marks[0].click()
    $('#play').click();assert(!player.paused)
    for(let f=0;f<g.frames;f++){
      step(f);check(g,f)
      stats.frames++
      stats.links+=2
    }
    player.paused=true
    player.ended=true
    mediaEvent('ended')
    assert.equal($('#play').getAttribute('aria-label'),'重播')
    $('#toggleScreen').click();step(1);check(g,1)
    $('#toggleScreen').click();assert(player.paused);assert.equal(pending.size,0)
    assert.equal(Math.floor(player.currentTime*fps),1)
    $('#advance').click();assert.equal($('#title').textContent,groups[(j+1)%groups.length].title)
    stats.groups++
  }
  location.hash='#tip'
  location.href=location.href.split('#')[0]+'?frame=229#tip'
  window.dispatchEvent(fire(window,'hashchange'))
  check(groups[1],229)
  mediaEvent('error')
  assert(!$('#err').hidden)
  $('#water').click()
  assert($('#err').hidden)
  assert.equal(stats.frames,672)
  assert.equal(stats.links,1344)
  return stats
}

