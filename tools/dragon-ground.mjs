// 无缝矿彩底层。三通道分别记录刻痕高度、颜料浓淡和散落的金箔。
// 使用周期格点生成凹凸和拉丝方向，纹理可跨越模型原有的 UV 接缝。
import sharp from 'sharp'
import {fileURLToPath} from 'node:url'
process.chdir(fileURLToPath(new URL('../',import.meta.url)))
const W=2048
const {abs,sin,cos,PI,floor,round,min,max}=Math
const raw={width:W,height:W,channels:3}
const data=Buffer.alloc(W*W*3)
let seed=73
function rnd(){
  seed=(Math.imul(1664525,seed)+1013904223)>>>0
  return seed/4294967296
}
const mix=(x,y,t)=>x+(y-x)*t
const byte=x=>round(255*min(1,max(0,x)))
const ease=t=>t*t*(3-2*t)
function tile(w,h=w){
  const a=Float32Array.from({length:w*h},()=>rnd()-.5)
  return (x,y)=>{
    const p=(x+2)*w,q=(y+2)*h,i=floor(p),j=floor(q)
    const u=i%w,v=j%h,xx=(u+1)%w,yy=(v+1)%h
    const fx=ease(p-i),fy=ease(q-j)
    return mix(mix(a[u+w*v],a[xx+w*v],fx),mix(a[u+w*yy],a[xx+w*yy],fx),fy)
  }
}
const marble=tile(6),mid=tile(23),aged=tile(104),mineral=tile(416)
const brush=tile(9,151),strokes=tile(54,673),leaf=tile(314),dust=tile(894)
for(let i=0;i<W;i++)for(let j=0;j<W;j++){
  const u=j/W,v=i/W,n=3*(i*W+j)
  const curl=marble(u,v),eddy=mid(u,v),salt=aged(u,v)
  const x=u+.056*curl+.023*eddy
  const y=v+.106*curl+.018*eddy+.004*salt
  const streak=.62*brush(x,y)+.38*strokes(x,y)
  const flecks=leaf(x,y)+dust(u,v)*.317
  const foil=min(1,max(0,(flecks-.399-.104*eddy)*10.16))
  const weft=cos(2*PI*(643*v+.116*eddy+.07*salt))*cos(2*PI*(589*u+.201*eddy))
  const cracks=max(0,1-abs(salt+.105*eddy-.19)*27.)
  const grain=mineral(u,v)*.438+(rnd()-.5)*.321
  data[n]=byte(.48+.24*salt+.174*weft+.259*grain+.258*streak+.057*foil-.134*cracks)
  data[n+1]=byte(.51+.225*curl+.387*eddy+.362*salt+.447*streak+.201*grain-.113*cracks)
  data[n+2]=byte(.098+.09*grain+.792*foil)
}
await sharp(data,{raw}).png().toFile('art/paint/dragon-ground.png')
const result=await sharp(data,{raw}).webp({quality:91,smartSubsample:true,effort:5}).toFile('public/textures/dragon-ground.webp')
console.log('矿彩',result.width,result.height,result.size)
