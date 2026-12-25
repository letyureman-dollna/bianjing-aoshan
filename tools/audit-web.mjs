// 离线版资产、三维分镜和书目指向的逐项一致性检查。无网络依赖。
import {readFile,readdir,mkdir,writeFile,stat} from 'node:fs/promises'
import {gunzipSync} from 'node:zlib'
import {createHash} from 'node:crypto'
import vm from 'node:vm'
import {strict as assert} from 'node:assert'
import {details,craftsmanship} from '../src/closeups.js'
import {references} from '../src/references.js'
import {chapters,order} from '../src/chapters.js'
import {fileURLToPath} from 'node:url'
process.chdir(fileURLToPath(new URL('../',import.meta.url)))
const qa='data/qa/validation/'
await mkdir(qa,{recursive:true})
const string=async file=>readFile(file,'utf-8')
const checksha=b=>createHash('sha256').update(b).digest('hex')
const report={mode:'构建与离线内容核对，不含浏览器测试',scenes:{},resources:{},links:0,views:0}
const contents=await string('delivery/上元灯录.html')
const script=contents.match(/<script>\s*;(\(async\(\)=>[\s\S]+?)<\/script>/)[1]
new vm.Script(script)
const manifest=JSON.parse(script.match(/const assets=(.+?)\n/)[1])
assert.deepEqual(manifest,JSON.parse(await string(qa+'single-manifest.json')))
const links=[...contents.matchAll(/<script type="application\/octet-stream" id="asset(\d+)">([^<]+)<\/script>/g)]
assert.equal(links.length,manifest.length)
assert.doesNotMatch(contents,/<(?:link|img|script|source|video|audio)[^>]+(?:href|src)="https?:\/\//i)
assert.doesNotMatch(contents,/<(?:script|img) [^>]*src="[^"]+"/i)
const found=new Set()
for(const [i,v] of manifest.entries()){
  const [,num,block]=links[i]
  assert.equal(Number(num),i)
  assert(!found.has(v.name))
  found.add(v.name)
  const packed=Buffer.from(block,'base64')
  assert.equal(packed.length,v.size)
  const body=v.gzip?gunzipSync(packed):packed
  assert.equal(body.length,v.bytes)
  assert(body.equals(await readFile('public/'+v.name)),v.name)
  assert(body.equals(await readFile('delivery/viewer/'+v.name)),v.name)
  report.resources[v.name]={bytes:body.length,sha256:checksha(body)}
}
for(const sub of ['stills','textures','models']){
  for(const f of await readdir('public/'+sub)){
    if(f.startsWith('.')||f==='kit.json')continue
    assert(found.has(sub+'/'+f),'遗漏 '+sub+'/'+f)
  }
}
const entry=contents.match(/<script id="entry-script" type="text\/javascript">([\s\S]+?)<\/script>/)[1]
new vm.Script(entry)
assert(contents.indexOf('id="entry-script"')<contents.indexOf('id="asset0"'))
assert(script.indexOf('await window.lanternGate.requested')>0)
assert.doesNotMatch(contents,/正在[上张]灯/)
const {notes,sources,supplements,chronicle}=JSON.parse(await string('content/research/汴京鳌山考据.json'))
const visits=[...details,...craftsmanship]
for(const n of notes){
  assert(chapters.song.views[n.view]&&entry.includes(n.topic)&&entry.includes(n.boundary)&&entry.includes(n.reading))
  assert(!('story' in n)&&chronicle.some(c=>c.id===n.chapter&&c.studies.includes(n.id)))
  if(n.detail)assert(visits.some(v=>v.id===n.detail&&v.index===n.view))
  for(const q of n.evidence)assert(entry.includes(q.text)&&entry.includes(sources[q.source].url))
}
const editions={...sources,...supplements}
for(const c of chronicle){
  assert(chapters.song.views[c.view]&&entry.includes(c.title)&&entry.includes(c.spot))
  assert(c.body.length>=3&&c.body.every(line=>entry.includes(line)))
  assert(!/为何|为什么|怎么才|如何|怎样|？/.test(c.title))
  assert(!/为何|本作|复原说明|据记载|本模型/.test(c.body.join('')))
  if(c.detail)assert(visits.some(v=>v.id===c.detail&&v.index===c.view))
  for(const e of c.evidence)assert(entry.includes(e.text)&&entry.includes(editions[e.source].url))
}
report.chronicle={sections:chronicle.length,excerpts:chronicle.reduce((s,c)=>s+c.evidence.length,0),sources:new Set(chronicle.flatMap(c=>c.evidence.map(e=>e.source))).size}
assert.deepEqual(report.chronicle,{sections:18,excerpts:50,sources:6})
report.notes={topics:notes.length,excerpts:notes.reduce((s,n)=>s+n.evidence.length,0),references:Object.keys(sources).length}
assert.deepEqual(report.notes,{topics:18,excerpts:31,references:8})
for(const key of ['fonts/bianjing.woff2','stills/song.webp']){
  const sample=await readFile('public/'+key)
  assert(contents.includes('base64,'+sample.toString('base64')))
  assert(sample.equals(await readFile('delivery/viewer/'+key)))
}
const embedded=Buffer.from(contents.match(/data:font\/woff2;base64,([A-Za-z0-9+=/]+)/)[1],'base64')
assert(embedded.equals(await readFile('public/fonts/shangyuan.woff2')))
assert(embedded.equals(await readFile('delivery/viewer/fonts/shangyuan.woff2')))
for(const sub of await readdir('delivery/viewer/assets')){
  if(sub.endsWith('.css')){
    const css=await string('delivery/viewer/assets/'+sub)
    assert.match(css,/url\((["']?)\.\.\/fonts\/shangyuan\.woff2/)
  }
}
for(const [scene,c] of Object.entries(chapters)){
  for (const ext of ['glb','json','irr'])assert(found.has('models/'+scene+'.'+ext))
  assert(found.has('stills/'+scene+'.webp'))
  const views=[]
  for(const v of c.views){
    assert(c.entries[v.ref]&&v.fov>0&&v.fov<100&&v.width>0)
    assert(v.eye.concat(v.look).every(Number.isFinite))
    views.push(v.label)
  }
  assert.equal(views.length,new Set(views).size)
  const notes=[]
  for (const [level,title,quote,text,label,id] of c.entries){
    assert(['载述','参照','推演','创作'].includes(level)&&title&&text&&label)
    const url=new URL(references[id]);assert.equal(url.protocol,'https:')
    notes.push([level,title,label,url.href])
  }
  assert(contents.includes(c.nav)&&contents.includes(c.description))
  report.scenes[scene]={title:c.nav,views,notes}
  report.links+=notes.length
  report.views+=views.length
}
assert.equal(report.views,10)
assert.equal(report.links,8)
report.closeups=details.map(d=>{
  assert(chapters.song.views[d.index]&&chapters.song.entries[d.ref])
  assert(d.eye.concat(d.look).every(Number.isFinite)&&d.frame>0&&d.frame<=384&&d.width>0&&d.fov>0&&d.fov<110)
  assert(contents.includes(d.title)&&contents.includes(d.caption))
  return d.id
})
assert.equal(report.closeups.length,34)
assert.equal(new Set(report.closeups).size,34)
report.craft=craftsmanship.map(d=>{
  assert(chapters[d.scene].views[d.index]&&chapters[d.scene].entries[d.ref])
  assert(d.eye.concat(d.look).every(Number.isFinite)&&d.width>0&&d.fov>0&&d.fov<110)
  assert(contents.includes(d.title)&&contents.includes(d.caption))
  return d.id
})
assert.equal(new Set([...report.closeups,...report.craft]).size,34+report.craft.length)
assert.deepEqual(order,['song'])
assert.deepEqual(Object.keys(chapters),order)
assert.equal(report.craft.length,18)
assert.deepEqual([...new Set(craftsmanship.map(d=>d.scene))],order)
report.offline={file:'上元灯录.html',sha256:checksha(contents),count:manifest.length,fontSize:embedded.length,bytes:(await stat('delivery/上元灯录.html')).size}
await writeFile(qa+'offline-report.json',JSON.stringify(report,null,2))
console.log(report.offline,report.views+' 个基础机位，'+(report.closeups.length+report.craft.length)+' 个近景，'+report.links+' 条史料注释')

