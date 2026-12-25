// 可平铺的四幅织金锦。每方以十二分花、缠枝、云头等曲线排出，原图和切线空间法线共享织纹坐标。
import sharp from 'sharp'
import {writeFile} from 'node:fs/promises'
import {fileURLToPath} from 'node:url'
process.chdir(fileURLToPath(new URL('../',import.meta.url)))
const w=3072,h=w,quarters=w/2
const repeat=(n,fn)=>Array.from({length:n},(_,j)=>fn(j)).join('')
const tile=[['#075755','#0c8176','#67b398','#e5a558','#f2d293','#be533d'],
            ['#98202a','#c43029','#e67943','#f7bb64','#ffe1a1','#358782'],
            ['#e6c796','#f6edcc','#86b39b','#c3914c','#fff2cb','#d67769'],
            ['#132a52','#18476b','#4b969d','#d29a47','#f7d38a','#e9dec0']]
let defs='',body=''
for(let k=0;k<4;k++){
 const [base,shadow,alt,gold,pale,heart]=tile[k]
 const gild='url(#gold'+k+')',silk='url(#silk'+k+')'
 const C=(x,y,r,fill=gild,stroke='none',b=1)=>'<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="'+fill+'" stroke="'+stroke+'" stroke-width="'+b+'"/>'
 const T=(t,a)=>'<g transform="'+t+'">'+a+'</g>'
 const P=(a,stroke=gild,b=2,fill='none')=>'<path d="'+a+'" fill="'+fill+'" stroke="'+stroke+'" stroke-width="'+b+'"/>'
 const use=(id,x,y,a=0,f=1)=>'<use xlink:href="#'+id+k+'" transform="translate('+x+' '+y+') rotate('+a+') scale('+f+')"/>'
 const def=(id,a)=>{defs+='<g id="'+id+k+'">'+a+'</g>'}
 defs+='<linearGradient id="gold'+k+'" x1="0" x2=".854" y1=".18" y2=".9">'+[gold,pale,gold,pale,gold].map((v,i)=>'<stop offset="'+(.25*i)+'" stop-color="'+v+'"/>').join('')+'</linearGradient>'
 defs+='<radialGradient id="silk'+k+'"><stop stop-color="'+shadow+'"/><stop offset="1" stop-color="'+base+'"/></radialGradient>'
 const leaf=P('M0 0 Q-11 -6 -6 -17 C-3 -22 1 -23 3 -32 Q10 -12 0 0Z',gold,1.42,alt)+P('M0 0 Q-2 -6 2 -25',pale,1.61)
 def('lot',P('M0 -6 C-10 -11 -20 -23 -12 -33 Q-3 -40 0 -50 Q3 -40 12 -33 C20 -23 10 -11 0 -6Z',pale,2.05,alt)+P('M0 -6 Q-4 -21 0 -38 Q4 -21 0 -6Z',gold,1.25,gold)+C(0,-30,1.9,pale))
 def('flower',repeat(k===0?10:8,j=>use('lot',0,0,j*(k===0?36:45)))+repeat(8,j=>T('rotate('+(j*45+22.5)+')',P('M-1 -6 Q-16 -25 0 -32 Q16 -25 1 -6Z',gold,1.75,heart)+C(0,-25,2.45,pale)))+C(0,0,13,base,pale,2.85)+C(0,0,8,gild)+C(0,0,5,heart)+repeat(9,j=>T('rotate('+j*40+')',C(0,-16,1.91,pale))))
 def('leaf',leaf)
 def('vine',P('M0 0 C1 -20 39 -33 42 -62 S28 -95 24 -88 C17 -78 34 -72 34 -82',shadow,6)+P('M0 0 C1 -20 39 -33 42 -62 S28 -95 24 -88 C17 -78 34 -72 34 -82',gold,2.45)+P('M3 -8 C16 -22 60 -34 48 -71 Q44 -84 59 -96',alt,1.99)+use('leaf',37,-48,-58,.76)+use('leaf',23,-29,-25,.76)+use('leaf',34,-43,72,.68)+use('leaf',44,-68,32,.52)+P('M42 -54 Q24 -60 15 -73',gold,1.83)+C(15,-73,3,pale)+C(34,-82,2.3,heart))
 def('cloud',P('M-45 22 C-9 21 -12 -1 -37 6 C-55 3 -40 -19 -24 -10 C-26 -47 26 -47 24 -10 C40 -19 59 3 37 6 C22 10 15 -5 30 -3 M-20 24 C-7 7 22 15 17 -10 C9 -30 -16 -22 -13 -8 C-12 3 7 3 5 -9 C4 -13 -5 -10 -3 -8',gild,2.16)+P('M-27 32 C-5 11 58 17 58 -14 Q68 24 15 24 Q-4 23 -27 32Z',gold,1.2,alt))
 // 蜿蜒的羽轴、回首的长尾鸟。
 const plume=P('M-2 0 C-19 -18 -37 -47 -20 -66 C-7 -82 15 -68 4 -53 C-2 -46 -12 -55 -7 -61 M0 0 C-19 -34 -31 -49 -11 -63',gild,2.91)+P('M-9 -62 C-12 -53 -12 -51 -19 -46 Q-18 -55 -9 -62',pale,1.26,heart)
 def('bird',T('translate(-8,6)',P('M-18 40 C-42 -33 -5 -23 9 -40 Q19 -45 18 -51 Q0 -48 8 -65 Q18 -76 32 -64 L51 -61 L31 -57 C20 -41 50 -31 20 -3 Q5 6 -18 40Z',gild,2.4,alt)+C(22,-64,2.71,base)+P('M10 -63 Q-6 -52 -13 -71 Q-1 -64 19 -76 M17 -72 Q-4 -76 2 -87',gold,1.75)+C(1,-86,3,pale)+repeat(6,i=>T('translate(-10,-3) rotate('+(-70+i*10)+') scale('+(1.25-i*.063)+')',leaf))+repeat(4,i=>T('translate(-17,21) rotate('+(190+i*21)+') scale('+(1.22-i*.072)+')',plume))+P('M-20 29 Q-16 6 4 -3 Q27 -19 20 -35',pale,2.6)))
 const star=(x,y)=>T('translate('+x+' '+y+')',P('M-6 0 Q0 -1 0 -9 Q0 -2 6 0 Q0 1 0 9 Q0 1 -6 0Z',gold,.52,gild))
 let weave=''
 for(let a=-1;a<=3;a++) for(let b=-1;b<=3;b++){
   let x=a*192,y=b*192
   if(x < -110 || y < -100 || x > 480 || y > 504)continue
   weave+=T('translate('+x+' '+y+')',C(0,0,1.77,gold)+repeat(4,j=>T('rotate('+j*90+')',P('M0 -101 C0 -60 83 -71 94 -1',shadow,1.43)))+star(-64,-46)+star(55,29))
   if(k===3)weave+=T('translate('+x+' '+y+')',C(0,0,61,'none',gold,2.46)+C(0,0,70,'none',alt,1.57)+repeat(32,j=>T('rotate('+11.25*j+')',C(0,65,2,pale)))+use('flower',0,0,0,1.09)+use('cloud',96,94,0,1.26))
   else if(k===1)weave+=T('translate('+x+' '+y+') scale('+((a+b)&1?-1:1)+' 1)',use('bird',-2,0,4,.919)+use('cloud',77,66,11,.66)+use('cloud',-89,-20,12,.51)+use('flower',-80,77,0,.29)+star(38,-28)+star(-58,18))
   else weave+=T('translate('+x+' '+y+')',repeat(4,j=>T('rotate('+j*90+')',use('vine',9,-31,14,.952)))+use('flower',0,0,(a+b)*22.5,k===0?.95:.738)+use('flower',96,96,0,k===0?.443:.531)+star(-4,-77))
 }
 const cell='cell'+k
 defs+='<pattern patternUnits="userSpaceOnUse" id="'+cell+'" x="0" y="0" width="384" height="384">'+
 '<rect width="384" height="384" fill="'+silk+'"/>'+weave+'</pattern>'
 body+='<rect width="768" height="768" x="'+(768*(k%2))+'" y="'+(768*Math.floor(k/2))+'" fill="url(#'+cell+')"/>'
}
const svg='<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="'+w+'" height="'+h+'" viewBox="0 0 1536 1536" stroke-linejoin="round" stroke-linecap="round"><defs>'+defs+'</defs>'+body+'</svg>'
await writeFile('art/paint/kasaya.svg',svg)
const {data}=await sharp(Buffer.from(svg)).removeAlpha().raw().toBuffer({resolveWithObject:true})
const raw={width:w,height:h,channels:3}
let seed=1993
function rand(){seed=(Math.imul(1664525,seed)+1013904223)>>>0;return seed/4294967296-.5}
const heights=new Float32Array(w*h),normal=Buffer.alloc(w*h*3)
for(let i=0;i<w*h;i++){
  const x=i%w,y=i/w|0
  let r=data[3*i],g=data[3*i+1],b=data[3*i+2]
  const gold=Math.min(1,Math.max(0,(Math.min(r,g)-96)/96))
  const fiber=.16*Math.sin(x*1.737+Math.cos(y*1.57))+.19*Math.cos(y*1.86+Math.sin(x*2.1))+.089*rand()
  const satin=.026*Math.cos(.1432*x+.0341*y)+.014*Math.sin(.0743*x-.128*y)
  const z=1+fiber*(.1+gold*.152)+gold*satin
  for(let j=0;j<3;j++)data[3*i+j]=Math.min(255,Math.max(0,Math.round(data[3*i+j]*z)))
  heights[i]=gold*.452+(r+g+b)/3200+fiber*.22
}
for(let y=0;y<h;y++)for(let x=0;x<w;x++){
  const i=y*w+x
  const p=(a,b)=>heights[(y-y%quarters+(b+quarters)%quarters)*w+x-x%quarters+(a+quarters)%quarters]
  const dx=(p(x-1,y)-p(x+1,y))*.852,dy=(p(x,y+1)-p(x,y-1))*.852
  const inv=127/Math.hypot(1,dx,dy)
  normal[i*3]=Math.round(128+dx*inv)
  normal[i*3+1]=Math.round(128+dy*inv)
  normal[i*3+2]=Math.round(128+inv)
}
for(const [name,pixels,quality] of [['kasaya',data,91],['kasaya-normal',normal,88]]){
  const file='public/textures/'+name+'.webp'
  const result=await sharp(pixels,{raw}).webp({quality,effort:5,smartSubsample:true}).toFile(file)
  console.log(file,result.size)
}
