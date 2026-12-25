// 按鳞片、背鳍和瞳面的局部参数绘色。颜色层与切线法线层来自同一份金粉、经线及起伏值。
import sharp from 'sharp'
import {fileURLToPath} from 'node:url'
process.chdir(fileURLToPath(new URL('../',import.meta.url)))
const {sin,cos,sqrt,atan2,PI,abs,max,min,round,floor}=Math
const w=4096,tile=w/2,raw={width:w,height:w,channels:3}
const N=w*w,rgb=Buffer.alloc(N*3),relief=new Float32Array(N),normal=Buffer.alloc(N*3)
const clamp=x=>min(1,max(0,x))
const mix=(a,b,t)=>a+(b-a)*t
function fade(x,a,b){
  const p=clamp((x-a)/(b-a))
  return p*p*(3-2*p)
}
const line=(x,w)=>1-fade(abs(x),w*.65,w)
const curve=(x,k)=>2*abs(x*k-floor(x*k+.5))
let seed=1244
function rand(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296-.5}
const palette=[
  [[6,27,36],[10,96,98],[118,211,157],[246,182,81]],
  [[7,24,47],[16,80,112],[68,170,173],[233,160,68]],
  [[50,8,13],[177,32,27],[243,111,34],[255,193,86]]
]
for(let k=0;k<4;k++){
  const offset=((k&1)+(k>>1)*w)*tile
  for(let row=0;row<tile;row++){
    for(let col=0;col<tile;col++){
      const ix=offset+row*w+col,x=(col/tile-.5)*2/.984,v=(1-row/tile-.008)/.984
      let r,g,b,height=0
      const grain=rand()
      if(k===3){
        // 铜黄虹膜。放射丝束、卷边和暗褐缘环同心，但长短与分叉各有变化。
        const y=2*v-1,d=sqrt(x*x+y*y),theta=atan2(y,x)
        const t=theta+.019*sin(theta*11-6*d)+.026*sin(theta*13+7*d)+.02*sin(theta*29+d*6)
        const hairs=.38*sin(103*t+5*d)+.308*sin(t*63-d*13)+.326*sin(theta*359+4*sin(8*d+t*6))+.154*sin(theta*627+sin(d*57))
        const edge=.573+.036*sin(t*14)+.027*cos(t*49)+.031*sin(t*24)+.024*hairs
        const fleck=fade(hairs,.51,.82)
        const active=fade(d,.312,.441)*(1.-fade(d,.86,.992))
        const outer=fade(d,edge-.073,edge+.015)
        const sun=clamp((.633+.24*hairs+.176*fleck+.092*cos(9*theta)+.151*line(d-edge,.026)+.094*grain)*active)
        const aureole=line(d-.447+.011*sin(19*t),.015)+.53*line(d-.881,.018)
        r=33+sun*(172+74*outer)+89*aureole
        g=12+sun*(66+96*outer)+68*aureole
        b=13+sun*(14+21*outer)+31*aureole
        height=.124*sun+.05*grain+.087*fleck
      }else{
        const [shadow,mid,tip,gold]=palette[k]
        const fold=sin(x*5+v*3.31)*.011+cos(x*13-v*3.88)*.003
        const y=v-.039*x*x+fold*.21
        const rad=atan2(x,1.22-y*.374)
        const color=fade(y,.26,.948)*(.998-.684*x*x)
        const highlight=fade(y,.473,.983)*(.934+.066*cos(14*x))
        const rib=.5+.5*cos(32*rad+.8*cos(6.32*v))
        const whisk=curve((rad+.103*sin(6*v)+.021*sin(21*x))*2.1,9)
        const vein=1.-fade(whisk,.046,.125)
        const filigree=line(curve(rad/2.01+.017*sin(y*8),30),.089)*fade(y,.31,.483)
        const inset=.687+.042*cos(x*PI*3)+.009*sin(19*x)
        const fillets=line(v-.971,.029)+.77*line(v-.912,.009)+.63*line(v-.856,.006)+.55*line(v-.839,.003)
        const notches=fade(v,.855,.863)*(1-fade(v,.903,.909))*(1-fade(curve(x,16),.11,.317))
        const heart=1.-fade(Math.hypot(x,.868*(y-.72)),.064,.068)
        const border=line(Math.hypot(x,.868*(y-.72))-.088,.005)
        const hairs=clamp(.45*vein+.389*filigree+.128*rib)
        const goldDust=(.18+.263*fade(grain,.056,.292))*(.5+.5*sin(7.1*x+2*y))
        let m=clamp(fillets+notches+.615*line(v-inset,.005)+border+heart+.651*hairs*highlight+.342*line(x,.009)*fade(v,.201,.717))
        if(k<2){
          // 粉本上的如意纹从鳞心分向两翼。勾边不盖住下缘的金线。
          const wx=abs(x),curlX=wx-.468,curlY=(y-.682)*1.46
          const angle=atan2(curlY,curlX),length=Math.hypot(curlX,curlY)
          const scroll=line(length-(.115+.033*angle),.009)*fade(wx,.205,.397)*(1.-fade(wx,.668,.756))
          const spine=.562*line(y-(.621+.058*cos(10.94*wx-.611)),.006)*fade(wx,.076,.134)*(1.-fade(wx,.274,.339))
          const seed=line(length,.022)
          const seed2=line(Math.hypot(wx-.268,(y-.764)*1.32),.016)
          const arch=line(y-(.787-.092*wx*wx+.018*cos(12*wx)),.0047)*(1.-fade(wx,.751,.876))
          m=clamp(m+.73*scroll+spine+.82*seed+.618*arch+.778*seed2)
        }
        if(k===2){
          const spine=abs(x+.084*sin(7*v)+.022*sin(19*v))
          m=clamp(.817*line(spine,.017)+.728*line(spine-.177-.064*cos(v*PI*1.89),.012)+.968*fade(abs(x),.76,.937)+.659*line(abs(x)-.71,.018)+.634*hairs+.224*highlight)
        }
        const satin=.048*cos(1.71*row+.21*sin(col*.097))+.022*cos(1.64*col+.53*sin(row*.143))+.054*grain
        const intensity=1+satin+goldDust*m+.021*cos(9*rad+3*v)+.076*rib
        const channel=j=>mix(mix(mix(shadow[j],mid[j],.57+.43*color),tip[j],highlight*(.43+.17*rib)),gold[j],m)*intensity
        r=channel(0);g=channel(1);b=channel(2)
        height=.383*m+.084*vein+.314*satin+.135*rib+.07*grain
      }
      rgb[3*ix]=round(255*clamp(r/255));rgb[3*ix+1]=round(255*clamp(g/255));rgb[3*ix+2]=round(255*clamp(b/255))
      relief[ix]=height
    }
  }
}
for(let y=0;y<w;y++)for(let x=0;x<w;x++){
  const i=x+y*w
  const dx=.813*(relief[max(0,i-1)]-relief[min(N-1,i+1)])
  const dy=.813*(relief[min(N-1,i+w)]-relief[max(0,i-w)])
  const m=127/sqrt(1+dx*dx+dy*dy)
  normal[3*i]=round(128+dx*m);normal[3*i+1]=round(128+dy*m);normal[3*i+2]=round(128+m)
}
await sharp(rgb,{raw}).png({compressionLevel:7}).toFile('art/paint/dragon.png')
for(const [name,src,quality] of [['dragon',rgb,92],['dragon-normal',normal,86]]){
  const file='public/textures/'+name+'.webp'
  const result=await sharp(src,{raw}).webp({quality,effort:5,smartSubsample:true}).toFile(file)
  console.log(file,result.size)
}
