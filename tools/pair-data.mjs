// 读数来自驱动镜头和机关的同一个函数。每行依次为左机位、右机位、三项示意值。
import {atPair,pairFps,pairs} from '../src/paired.js'
import {cycle} from '../src/mechanics.js'
import {tipOffset,bucketTip,waterBudget} from '../src/hydraulics.js'
import {readFileSync,writeFileSync,existsSync} from 'node:fs'
import {strict as assert} from 'node:assert'
import {fileURLToPath} from 'node:url'
process.chdir(fileURLToPath(new URL('../',import.meta.url)))
const read=p=>JSON.parse(readFileSync(p,'utf8'))
const asset=id=>read('public/models/'+id+'.json')
const w=asset('song').info.winch
const degrees=r=>r*180/Math.PI
const digits=(n,d)=>Number(n.toFixed(d))
const info={
  water:{
    title:'一桶水，两处时间',short:'指间飞泉',era:'北宋 · 汴京',sides:['山前 · 指间飞泉','山后 · 辘轳与木柜'],topics:[3,4,5],
    question:'山后的木桶还没升起，山前为什么已经出水？',
    explain:'先看左边文殊手前的五道水。右边木桶升到顶，柜里的余水仍在供应喷口。等阀门合上，再看空中的那段水，它还要飞一会儿才落进池里。',
    source:'孟元老记下“绞水”“木柜贮之”和“逐时放下”。每尊造像各出五道水。循环时长、开度、桶槽和分水管都出自本作的推演。',
    how:'柜中水深按模型可用深度计。十口均分，一轮提水 ' + waterBudget.volume.toFixed(3) + ' 模型立方米，折合全开 ' + waterBudget.valveSeconds.toFixed(2) + ' 秒。蓝线表示管线走向。水面和飞沫经过简化，未作管损、承重或回水验算。',
    marks:[[0,'取水'],[73,'提桶'],[155,'水过桶沿'],[181,'注入木柜'],[230,'阀已合'],[265,'水落尽'],[320,'再开阀']],
    metrics:[['桶心高度','模型米',2],['木柜水深','%',2],['阀门开度','%',0]],
    values:s=>{
      const x=cycle(s.time),o=tipOffset(bucketTip(x.t),w)
      return [w.minHeight+(w.maxHeight-w.minHeight)*x.lift+o.dy,100*x.level,100*x.valve]
    }
  },
  tip:{
    title:'桶沿翻过去的一刻',short:'翻桶拨叉',era:'北宋 · 汴京',sides:['桶侧 · 短轴与拨叉','桶前 · 过槽入柜'],topics:[4,5],
    question:'木桶悬在绳上，怎样让它朝着槽口倾斜？',
    explain:'这段把 3 秒的动作放慢到 12 秒。桶侧的短轴升入托座，与拨叉同轴。旁边的销子随拨叉转动。桶口回正时，先前倒出的水仍在向前走。',
    source:'《东京梦华录》交代了辘轳和木柜，没写怎样卸水。这个带短轴、偏置拨销和木槽的方案只用来检验一种可能的动作。',
    how:'倾角以直立为零。绳长变化只计翻桶引起的补偿量，以桶直立时为基准，正值放绳，负值收绳。时刻从本轮开始取水算起。这里只检验几何关系，未核算人力和摩擦。',
    marks:[[0,'靠近'],[72,'短轴就位'],[120,'沿口溢流'],[143,'水到槽口'],[194,'倾角最大'],[220,'水入柜'],[239,'桶回正']],
    metrics:[['桶身倾角','°',1],['绳长变化','模型厘米',1],['提水时刻','秒',3]],
    values:s=>{const {t}=cycle(s.time),angle=bucketTip(t);return [degrees(angle),-100*tipOffset(angle,w).paid,t]}
  },
}
const data={fps:pairFps,groups:[],lifting:{volume:waterBudget.volume,rise:w.maxHeight-w.minHeight,period:pairs.water.frames/pairFps,rho:1000,g:9.81}}
assert.deepEqual(Object.keys(info),Object.keys(pairs))
for(const [key,group] of Object.entries(info)){
  const {frames,scenes}=pairs[key]
  const {values,...copy}=group
  const ticks=[]
  const masters=[0,1].map(i=>{
    const fn='data/qa/studies/'+key+'-'+i+'.json'
    return existsSync(fn)?read(fn):null
  })
  for(let i=0;i<frames;i++){
    const sides=[0,1].map(k=>atPair(key,i,k))
    const [l,r]=sides
    assert(l.time===r.time&&l.frame===i&&r.frame===i)
    for(let j=0;j<2;j++){
      const m=masters[j]
      if(m){
        assert.equal(m.frames.length,frames)
        assert(m.frames[i].f===i&&m.frames[i].v===sides[j].view&&m.frames[i].t===sides[j].time)
      }
    }
    const row=values(l,r)
    assert(row.length===3&&row.every(Number.isFinite))
    ticks.push([l.view,r.view,...row.map((n,j)=>digits(n,group.metrics[j][2]))])
  }
  assert(group.marks[0][0]===0&&group.marks.every(([n],j,all)=>n>=0&&n<frames&&(!j||n>all[j-1][0])))
  const limits=group.metrics.map((v,i)=>[Math.min(...ticks.map(row=>row[i+2])),Math.max(...ticks.map(row=>row[i+2]))])
  const at=i=>ticks[i].slice(2)
  if(key==='water'){
    assert.deepEqual(at(0),[1.14,87.5,100])
    assert(at(230)[2]===0&&at(329)[2]===100)
  }else if(key==='tip')assert(limits[0][1]===101.5&&limits[1][1]===26.3)
  data.groups.push({key,...copy,frames,scenes,ticks,limits})
  console.log(key,frames,limits,at(Math.floor(frames/2)))
}
const total=data.groups.reduce((n,g)=>n+g.frames,0)
assert.equal(total,672)
writeFileSync('data/assets/studies.json',JSON.stringify(data))
console.log('逐帧读数',total,2*total,'个视点')

