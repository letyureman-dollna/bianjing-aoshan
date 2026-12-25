// 按互动页实际的菜单、进度条与键盘路径回读近观。每个镜头记录实绘负载，便于复查高倍率下的轮廓。
import {strict as assert} from 'node:assert'
import {readFile} from 'node:fs/promises'
import {Vector3} from 'three'
import {craftsmanship} from '../src/closeups.js'
import {chapters} from '../src/chapters.js'
const $=q=>document.querySelector(q)
function profile(A){
  const records={}
  const originals=[]
  A.scene.traverseVisible(o=>{
    if(!o.isMesh)return
    const old=o.onBeforeRender
    const group=o.isInstancedMesh?o.name.replace(/^((?:Far)?(?:Visitor|Effigy))_.*/,'$1'):o.parent.name
    originals.push([o,old])
    o.onBeforeRender=function(r,s,c,g,m,b){
      const key=(c===A.camera?'main':'mirror')+'/'+group
      const count=b?.count??g.index?.count??g.attributes.position?.count??0
      records[key]=(records[key]||0)+Math.min(count,g.drawRange.count)*(o.count??1)/3
      return old.call(this,r,s,c,g,m,b)
    }
  })
  A.draw(0)
  for(const [o,f] of originals)o.onBeforeRender=f
  return {triangles:A.renderer.info.render.triangles,calls:A.renderer.info.render.calls,parts:Object.fromEntries(Object.entries(records).sort((a,b)=>b[1]-a[1]).slice(0,45))}
}
// 对照保留上一版单文件生成的原始图与机位。像素、时间、投影和曝光分别检查。
async function reshoot({A,report,options,snapshot,W,H}){
  const key=W===3840?'lamp-4k':'lamp'
  const baseline=JSON.parse(await readFile('data/qa/validation/'+key+'-before/results.json','utf8'))
  assert.equal(options.get('folder'),key+'-after')
  assert(options.has('embedded')&&[1920,3840].includes(W)&&W*9===H*16)
  assert.equal(baseline.views.length,8)
  assert.notEqual(baseline.offline.hash,report.offline.hash)
  A.lock(W,H,1);A.state.play=false
  for(const ref of baseline.views){
    const q=craftsmanship.find(v=>v.id===ref.name)
    assert(q&&q.scene===ref.scene)
    const index=q.index||0
    assert.equal(index,ref.index)
    assert(await A.select(q.scene,index))
    A.controls.minDistance=.138
    A.fx.temporal.reset()
    const time=(q.frame-1)/24
    const origin=q.follow?A.mechanics.track(time)[q.follow]:[0,0,0]
    const shift=p=>p.map((value,i)=>value+origin[i])
    const focus=new Vector3(...q.eye).distanceTo(new Vector3(...q.look))+(q.shift||0)
    A.paint({eye:shift(q.eye),look:shift(q.look),fov:q.fov,time,phase:1,exposure:q.ev,aperture:q.focus,focus,dt:0})
    await snapshot(q.id,10)
    const row=report.views.at(-1)
    Object.assign(row,{fov:A.camera.fov,ev:A.renderer.toneMappingExposure})
    for(const k of ['fov','ev','name','scene','index','clock','gain','w','h','eye','look','error']){
      assert.deepEqual(row[k],ref[k],q.id+' '+k)
    }
  }
  assert.equal(report.views.length,8)
}
export async function testCraft({A,report,options,click,slide,snapshot,ready,expect,W,H}){
  if(options.get('craftTest')==='compare')return reshoot({A,report,options,snapshot,W,H})
  const key=code=>document.body.dispatchEvent(Object.assign(new window.Event('keydown',{code,bubbles:true,cancelable:true}),{code}))
  const S=A.state
  if(S.play)click('#play')
  const scenes=[...new Set(craftsmanship.map(q=>q.scene))]
  const run=options.get('craftTest')
  assert.equal(new Set(craftsmanship.map(q=>q.id)).size,craftsmanship.length)
  report.samples={}
  for(const id of (run&&run!=='all'?run.split(','):scenes))for(const index of new Set(craftsmanship.filter(v=>v.scene===id).map(v=>v.index))){
    const lenses=craftsmanship.filter(d=>d.scene===id&&d.index===index)
    if(id!==S.id){assert(await A.select(id));await ready(id)}
    if(S.detail&&options.get('detail'))assert.equal(S.detail.id,options.get('detail'))
    click('[data-view="'+index+'"]')
    assert(!$('#detailBar').hidden&&!S.detail)
    if(options.has('profile'))report.samples[id]=profile(A)
    click('#lookCloser')
    assert.equal(A.view().id,lenses[0].id)
    click('#detailMenu')
    assert.equal($('#detailChoices').children.length,lenses.length)
    key('Escape')
    assert($('#detailChoices').hidden&&S.detail)
    for(const [j,d] of lenses.entries()){
      click('#detailMenu')
      click('[data-detail="'+d.id+'"]')
      const check=()=>{
        assert.equal(A.view().id,d.id)
        assert.equal($('#headline').textContent,d.title)
        assert.equal($('#caption span').textContent,d.caption)
        assert.equal($('#detailBar [aria-pressed="true"]').textContent,d.label)
        assert.equal($('.interact').hidden,!d.control)
        assert(chapters[id].entries[d.ref])
      }
      check()
      A.draw(0)
      const a=A.camera.position.clone(),b=A.controls.target.clone()
      click('#recenter')
      A.resize(true)
      A.draw(0)
      check()
      assert(A.camera.position.distanceTo(a)<.00005&&A.controls.target.distanceTo(b)<.00005,d.id+' 画面回中')
      assert(Math.abs(A.u.clock.value-d.time)<.0001,d.id+' 时间')
      const fit=A.fit(A.view())
      assert(A.camera.position.distanceTo(fit.eye)<.00006,d.id+' 目视点')
      assert(Math.abs(A.fx.air.uniforms.focus.value-a.distanceTo(b)-(d.shift||0))<.0002,d.id+' 合焦')
      assert(Math.abs(A.renderer.toneMappingExposure-d.ev)<.001)
      if(options.has('profile'))report.samples[d.id]=profile(A)
      await snapshot(d.id,Number(options.get('warm')||4))
      click('#detailBar [data-step="1"]')
      assert.equal(A.view().id,lenses[(j+1)%lenses.length].id)
      key('ArrowLeft')
      check()
    }
    key('Escape')
    assert(!S.detail&&$('#lookCloser')&&S.index===index)
    const pick=lenses.find(d=>d.hit&&!d.follow&&!d.cut)
    if(pick&&index===0){
      A.draw(0)
      const pt=new Vector3(...pick.look).project(A.camera)
      if(Math.abs(pt.x)<1&&Math.abs(pt.y)<1&&pt.z<1){
        for(const type of ['pointerdown','pointerup']){
          const evt=new window.Event(type,{bubbles:true,cancelable:true})
          Object.assign(evt,{clientX:(pt.x+1)*W/2,clientY:(1-pt.y)*H/2,button:0,pointerId:1,isPrimary:true,pointerType:'mouse',buttons:type==='pointerdown'?1:0})
          $('#view').dispatchEvent(evt)
        }
        assert(S.detail?.id===pick.id||S.index>0,id+' 点击近景')
        report.actions.push({id,target:pick.id,observed:S.detail?.id||S.index})
      }
    }
    click('[data-view="'+index+'"]')
    expect(!S.detail&&S.id===id,id+' 近观、说明、控制与退出共 '+lenses.length+' 处')
  }
}
