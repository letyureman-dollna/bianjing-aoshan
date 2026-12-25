// 直接行走、自动择路与动态切景共用展映网页的输入路径。可在离线成品上复测。
import assert from 'node:assert/strict'
import {stops,street,eyeLevel} from '../src/footpaths.js'
export async function walkTest({A,report,click,snapshot,advance,expect,options}){
  const $=s=>document.querySelector(s),canvas=$('#view'),pad=$('#walkStick')
  const fire=(where,type,attrs={})=>{
    const e=Object.assign(new window.Event(type,{cancelable:true,bubbles:true}),attrs)
    where.dispatchEvent(e)
  }
  const key=(code,type='keydown')=>fire(window,type,{code})
  const pointer=(where,type,x,y,id=1)=>fire(where,'pointer'+type,{clientX:x,clientY:y,pointerId:id,button:0,isPrimary:true})
  pad.getBoundingClientRect=()=>({left:0,top:0,width:100,height:100})
  const S=A.state,M=A.stroll
  const moving=options.has('walking')
  const near=(a,b,tol=.0001)=>Math.abs(a-b)<tol
  if(options.has('walk'))expect(S.walk&&near(S.walk.x,stops.song[Number(options.get('walk'))][1]),'可从外部指定的步行位置进入')
  const summary=report.street={moving,routes:0,steps:0,clearance:1,longest:0,meters:0}
  for(const [id,list] of Object.entries(stops)){
    const field=street(id)
    if(id!==S.id)assert(await A.select(id))
    if(!S.walk)click('#stroll')
    expect(S.walk&&!A.controls.enabled&&document.body.classList.contains('onFoot'),'行走时关闭环绕控制，'+id)
    for(const [j,stop] of list.entries()){
      A.u.clock.value=j===5?12.6:15.18
      assert(M.go(j,true))
      assert(near(A.camera.position.y,eyeLevel)&&near(A.camera.position.x,stop[1])&&near(A.camera.position.z,stop[2]))
      assert($('#walkStops').children[j].getAttribute('aria-current')==='location')
      await snapshot('walk-'+id+'-'+j,4)
      if(id==='song'&&j===1){
        const both=A.mechanics.jets.map(a=>a.streams[0].mesh.material.uniforms)
        const a=both[0].liquidBackdrop.value
        expect(a?.type===A.fx.composer.readBuffer.texture.type&&both.every(m=>m.transmit.value===1&&m.liquidBackdrop.value===a),'近处十道射流共用一次真实灯影采样')
        const sheet=A.model.group.getObjectByName('近水倒影')
        expect(sheet?.visible&&sheet.scale.x>14,'两池共享同一张平面反射')
        click('[data-quality="fast"]');A.draw(0)
        expect(!sheet.visible&&both.every(m=>!m.liquidBackdrop.value&&m.transmit.value===0),'流畅档释放街面反射与折射')
        click('[data-quality="auto"]');A.draw(0)
      }
      if(!moving)continue
      for(let k=0;k<list.length;k++){
        if(k===j)continue
        M.go(j,true)
        click('[data-stop="'+k+'"]')
        assert(M.destination,'步行路线不可达 '+id+j+' → '+k)
        const d=M.destination.road.length
        summary.meters+=d;summary.longest=Math.max(summary.longest,d);summary.routes++
        let i=0
        while(M.destination&&i<3600){
          const t=[.016,.044,.052,.036,.11][i%5]
          const x=S.walk.x,z=S.walk.z,yaw=S.walk.yaw
          M.update(t)
          const c=field.distance(S.walk.x,S.walk.z)
          summary.clearance=Math.min(c,summary.clearance)
          assert(c>.4789,'步行交叠 '+id+j+' → '+k+' '+c)
          assert(near(A.camera.position.y,eyeLevel)&&Math.hypot(S.walk.x-x,S.walk.z-z)<2.55*t+.003)
          assert(Math.abs(Math.sin((S.walk.yaw-yaw)*.5))*2<1.57*t+.005)
          if(options.has('roadbook')&&j===0&&k===5&&i%100===27){
            A.u.clock.value=i*.053
            await snapshot('along-'+id+'-'+String(i).padStart(4,'0'),2)
          }
          summary.steps++;i++
        }
        assert(!M.destination&&near(S.walk.x,list[k][1])&&near(S.walk.z,list[k][2]))
      }
    }
    M.go(0,true)
    key('KeyW');advance(3,80);key('KeyW','keyup')
    expect(S.walk.z<list[0][2]-.119,'键盘移步，'+id)
    const yaw=S.walk.yaw
    pointer(canvas,'down',222,122);pointer(canvas,'move',333,280);pointer(canvas,'up',333,280)
    expect(Math.abs(S.walk.yaw-yaw)>.045,'拖动可转头，'+id)
    pointer(pad,'down',88,50,2);const x=S.walk.x;advance(4,98);pointer(pad,'up',88,50,2)
    expect(Math.abs(S.walk.x-x)>.065,'方向盘可侧移，'+id)
    const fov=A.camera.fov
    fire(canvas,'wheel',{deltaY:-176,deltaMode:0})
    expect(A.camera.fov<fov,'滚轮在原地看细节，'+id)
    click('#recenter')
    expect(near(S.walk.x,list[0][1])&&near(S.walk.z,list[0][2]),'回正到上个目的地，'+id)
    click('#walkPlay');expect(!S.play,'步行途中可以暂停机关，'+id)
    click('[data-stop="4"]')
    if(moving){
      assert(M.destination)
      key('KeyA');key('KeyA','keyup')
      expect(!M.destination,'手动操作接管自动行走，'+id)
      click('[data-stop="5"]');click('#stopWalk')
      assert(!M.destination)
      click('[data-stop="4"]');click('#skipWalk')
    }
    expect(!M.destination&&near(S.walk.x,list[4][1]),'允许直接到达，'+id)
    click('#history');advance()
    assert($('#archive').hasAttribute('open'));click('#closeBook')
    click('#walkLens')
    expect(!S.walk&&S.index===3,'从现场进入局部查看，'+id)
    key('KeyG')
    expect(S.walk&&near(S.walk.x,list[4][1])&&near(S.walk.z,list[4][2]),'从局部返回刚才的位置，'+id)
    click('#walkPlay');key('Escape')
    expect(!S.walk&&S.index===0&&A.controls.enabled,'退出后恢复环绕与全景，'+id)
    click('#gear');click('#walkLaunch')
    assert(S.walk&&$('#prefs').hidden)
    click('#leaveWalk')
    key('KeyG')
    assert(S.walk)
  }
  click('#logo')
  for(let i=0;i<400&&S.busy;i++)await new Promise(resolve=>setTimeout(resolve,20))
  advance()
  expect(S.id==='song'&&!S.walk&&S.index===0,'从步行返回鳌山正面')
  if(moving)assert.equal(summary.routes,stops.song.length*(stops.song.length-1))
  console.log('walk-test',JSON.stringify(summary))
  assert.deepEqual(report.errors,[])
}
