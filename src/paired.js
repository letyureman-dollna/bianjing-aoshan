// 两幅画共用同一帧号。网页接管和双画面影片使用同一套时间轴与机位。
import {cycle} from './mechanics.js'
export const pairFps=24
export const pairs={
  water:{frames:384,scenes:['song','song']},
  tip:{frames:288,scenes:['song','song']},
}
const limit=(v,a=0,b=1)=>Math.min(Math.max(v,a),b)
export function bucketCamera(time){
  const y=1.139+22.581*cycle(time).lift
  return {eye:[6.218,y+4.533,-23.45],look:[0,y+.461,-15.35],fov:39.7}
}
export function atPair(key,frame,side){
  if(!Object.hasOwn(pairs,key)||![0,1].includes(side)||!Number.isInteger(frame))return null
  const spec=pairs[key],f=limit(frame,0,spec.frames-1)
  const a=f/pairFps
  const s={key,frame:f,side,id:spec.scenes[side],view:0,time:a,phase:1,dir:0}
  if(key==='water'){
    s.time=a+12
    s.view=side?(f<141||f>=309?5:f<166?7:f<200?8:6):1
    if(s.view===5)Object.assign(s,bucketCamera(s.time))
  }
  if(key==='tip'){
    s.time=1.1+a/4
    s.view=side?(f<172?7:8):9
  }
  return s
}

