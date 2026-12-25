// 读取实际合成时的投影、画面与相机姿态。停住演示时钟，排除风、灯焰和水面的动作。
import {strict as assert} from 'node:assert'
import {Vector2} from 'three'

const range=list=>Math.max(...list)-Math.min(...list)
const fmt=x=>+x.toFixed(6)
export async function measure({A,gl,report,options,advanced,click,snapshot}){
  const {camera,renderer,fx,state}=A
  for(const mode of (options.get('quality')||'auto,fine,fast').split(',')){
    if(state.quality!==mode)click('[data-quality="'+mode+'"]')
    for(const idx of (options.get('testViews')||'0').split(',').map(Number)){
      A.choose(idx,{instant:true})
      state.play=false
      A.u.clock.value=2.7
      const {x:w,y:h}=renderer.getDrawingBufferSize(new Vector2())
      const pixels=Buffer.alloc(w*h*4),previous=Buffer.alloc(w*h*4)
      const offsets=[],eyes=[],signal=[],times=[]
      let count=0,sum=0,large=0,max=0,edge=0
      const old=fx.composer.render
      fx.composer.render=function(dt){
        const v=camera.projectionMatrix.elements
        offsets.push([v[8]*w/2,v[9]*h/2])
        eyes.push([...camera.position,...camera.quaternion,camera.fov])
        return old.call(this,dt)
      }
      try{
        for(let j=-18;j<33;j++){
          const start=performance.now()
          A.draw(0)
          if(j<0)continue
          gl.readPixels(0,0,w,h,gl.RGBA,gl.UNSIGNED_BYTE,pixels)
          assert.equal(advanced(),0)
          if(j>0){
            times.push(performance.now()-start)
            let diff=0
            for(let k=0;k<pixels.length;k+=4){
              const d=Math.abs(pixels[k]-previous[k])*.2126+Math.abs(pixels[k+1]-previous[k+1])*.7152+Math.abs(pixels[k+2]-previous[k+2])*.0722
              large+=Number(d>8)
              max=Math.max(max,d)
              diff+=d
              if(k>3)edge+=Math.abs(pixels[k+1]-pixels[k-3])
            }
            signal.push(fmt(diff/(w*h)));sum+=diff;count+=w*h
          }
          pixels.copy(previous)
        }
      }finally{fx.composer.render=old}
      const sample={mode,view:idx,w,h,frames:signal.length+1,pose:Math.max(...eyes[0].map((_,i)=>range(eyes.map(e=>e[i])))),
        shift:[0,1].map(i=>fmt(range(offsets.map(o=>o[i])))),mean:fmt(sum/count),above8pct:fmt(100*large/count),max:fmt(max),
        edge:fmt(edge/count),medianReadMs:fmt(times.sort((a,b)=>a-b)[Math.floor(times.length/2)])}
      console.log('稳定性',JSON.stringify(sample))
      ;(report.stability??=[]).push({...sample,signal,offsets:offsets.slice(-16)})
      assert.equal(sample.pose,0)
      if(!options.has('baseline')){
        assert.deepEqual(sample.shift,[0,0])
        assert(sample.mean<.04&&sample.above8pct<.01,JSON.stringify(sample))
      }
      await snapshot('steady-'+mode+'-'+idx,0)
    }
  }
}
