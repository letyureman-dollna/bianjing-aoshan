// 按经纬交错、土坯收缩和釉料流动生成可平铺的数据图。RGB 依次存放微高程、透光或釉厚、纤维或开片。
import sharp from 'sharp'
import {fileURLToPath} from 'node:url'
process.chdir(fileURLToPath(new URL('../',import.meta.url)))
const {sin,cos,min,max,round,floor,abs,pow,exp,sqrt,PI}=Math
let state=7815
function random(){state=(1664525*state+1013904223)>>>0;return state/4294967296}
const byte=v=>round(min(1,max(0,v))*255),mix=(a,b,t)=>a+t*(b-a),ease=t=>t*t*(3-2*t)
function noise(w,h=w){
  const samples=Float32Array.from({length:w*h},()=>random()-.5)
  return (u,v)=>{
    const x=(2+u)*w,y=(2+v)*h,i=floor(x),j=floor(y)
    const a=i%w,b=(a+1)%w,c=(j%h)*w,d=(c+w)%samples.length,f=ease(x-i)
    return mix(mix(samples[a+c],samples[b+c],f),mix(samples[a+d],samples[b+d],f),ease(y-j))
  }
}
const wave=noise(8),pool=noise(17),clay=noise(126),sand=noise(537),silk=noise(388,21),wrinkles=noise(11,61),fibers=noise(34,733)
const twopi=PI*2
function cloth(u,v){
  const a=wave(u,v),b=pool(u,v),pulp=clay(u,v),nub=sand(u,v),twist=silk(u,v),streak=fibers(u,v)
  const x=u*208+.26*a+.13*b+.096*twist
  const y=v*192+.44*a-.23*b+.08*streak+.065*pulp
  const thread=pow(.5+.5*cos(twopi*x),1.23),weft=pow(.5+.5*cos(twopi*y),1.31)
  const cross=cos(PI*x)*cos(PI*y)
  const ridge=max(thread*(.77+.27*cross),weft*(.76-.27*cross))
  const slub=pow(max(0,twist+.58*streak),3)
  const minFiber=.59*nub+.41*(random()-.5)
  const pleat=pow(.5+.5*cos(twopi*(16*v+.16*b+.054*a)),8)
  return [.188+.49*ridge+.21*slub+.171*minFiber+.185*pleat+.169*wrinkles(u,v),
    .80-.33*thread-.218*weft-.093*pleat+.30*pulp+.254*minFiber+.16*a+.12*streak,
    .472+.37*twist+.39*streak+.28*nub+.35*pulp+.146*ridge]
}
const glaze=noise(5),kiln=noise(37),run=noise(93,9),crack=noise(83),fracture=noise(21),dust=noise(788)
function ceramic(u,v){
  const a=glaze(u,v),b=kiln(u,v),p=run(u+.031*a,v+.011*b),g=sand(u,v)
  const x=u+.074*a+.007*b,y=v+.107*a+.007*g
  const hairline=max(0,1.-abs(crack(x,y)+.212*fracture(u,v)+.073*b)*59.)
  const spot=max(0,(g+dust(u,v)*.47-.404)*3.81)
  const n=.54*g+.46*(random()-.5)
  const oxide=clay(x,y)
  return [.517+.137*b+.115*p+.16*oxide+.078*n-.196*spot-.153*hairline,
    .501+.354*a+.193*b+.326*p+.162*oxide+.17*n-.291*spot-.118*hairline,
    .437+.29*b+.151*n-.196*hairline+.434*spot+.189*p]
}
const size=2048,raw={width:size,height:size,channels:3}
for(const [name,fn] of [['loom',cloth],['fired',ceramic]]){
  const data=Buffer.alloc(size*size*3)
  for(let y=0;y<size;y++)for(let x=0;x<size;x++){
    const k=3*(x+y*size),t=fn(x/size,y/size)
    data[k]=byte(t[0]);data[k+1]=byte(t[1]);data[k+2]=byte(t[2])
  }
  await sharp(data,{raw}).png().toFile('art/paint/'+name+'.png')
  console.log(name,await sharp(data,{raw}).webp({quality:94,smartSubsample:true,effort:5}).toFile('public/textures/'+name+'.webp'))
}
