// 将面部局部坐标的矿彩分布采样到 UV。几何在 icon_face.py 内独立建立。
import {execFileSync} from 'node:child_process'
import {fileURLToPath} from 'node:url'
import {createHash} from 'node:crypto'
process.chdir(fileURLToPath(new URL('../',import.meta.url)))
const w=1536,h=1792,out=Buffer.alloc(3*w*h)
let seed=2126
function noise(){
  seed=(Math.imul(1664525,seed)+1013904223)>>>0
  return seed/4294967296-.5
}
function stipple(x,y){
  return .45*Math.sin(x*371+y*317)+.32*Math.sin(y*220-x*461)+.8*Math.cos(y*69+x*53)*Math.sin(x*94-y*119)+.43*Math.sin(x*1100+3*Math.sin(y*592))
}
for(let i=0;i<h;i++){
  const z=.73-(i+.5)/h*1.4
  for(let j=0;j<w;j++){
    const u=(j+.5)/w-.5, x=Math.abs(u*1.2)
    const dx=(a,b,rx,ry)=>Math.exp(-(((x-a)/rx)**2+((z-b)/ry)**2))
    const g=stipple(u,z)+noise()*4+noise()*1.2
    const shadow=dx(.39,-.18,.13,.38)+.63*dx(.18,-.433,.21,.115)+dx(.27,.307,.196,.113)
    const cheek=dx(.254,-.117,.118,.093)+.32*dx(.279,-.086,.174,.153)+.14*dx(.062,-.161,.087,.053)
    const lid=dx(.172,.019,.123,.041)+.46*dx(.252,.006,.108,.066)+.26*dx(.134,-.065,.101,.041)
    const nose=dx(.061,-.134,.024,.069)+.73*dx(.064,-.188,.041,.021)+.32*dx(.053,-.232,.03,.041)
    const blush=dx(0,-.281,.113,.049)+.3*dx(0,-.305,.135,.081)+.29*dx(0,.13,.102,.04)
    const white=dx(.126,-.105,.119,.062)+.63*dx(0,.208,.116,.133)+.87*dx(0,-.393,.11,.053)+.6*dx(0,-.098,.03,.113)
    const pigment=[244-9*cheek-28*lid-10*blush-19*nose-19*shadow+white*6,
      209-39*cheek-54*lid-44*blush-27*nose-29*shadow+white*11,
      169-24*cheek-29*lid-13*blush-16*nose-21*shadow+white*16]
    for(let k=0;k<3;k++)out[3*(i*w+j)+k]=Math.min(255,Math.max(0,Math.round(pigment[k]+g)))
  }
}
const src='art/paint/gesso.png'
execFileSync('ffmpeg',['-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',w+'x'+h,'-i','pipe:0','-frames:v','1',src],{input:out})
execFileSync('cwebp',['-quiet','-q','94','-m','6',src,'-o','public/textures/gesso.webp'])
console.log(w,h,createHash('sha256').update(out).digest('hex'))
