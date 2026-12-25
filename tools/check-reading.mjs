// 执行各离线阅读页的交互逻辑，核对跨文件路径、机位参数、锚点及目录。
// 采用 Node.js 与 LinkeDOM。此测试不模拟浏览器 CSS 排版，也不请求外部链接。
import {parseHTML} from 'linkedom'
import {strict as assert} from 'node:assert'
import {createHash} from 'node:crypto'
import {fileURLToPath,pathToFileURL} from 'node:url'
import {resolve,relative,dirname,basename} from 'node:path'
import {readFileSync,statSync,writeFileSync,readdirSync,mkdirSync} from 'node:fs'
import {runInNewContext} from 'node:vm'
import {checkStudy} from './study-test.mjs'
import {chapters} from '../src/chapters.js'
import {stops} from '../src/footpaths.js'
process.chdir(fileURLToPath(new URL('../',import.meta.url)))
const dir=resolve(process.argv[2]||'delivery'),base=pathToFileURL(dir+'/')
const book='上元灯山史料核查.html',viewer='上元灯录.html'
const lab='附录/机关实验.html',preview=process.argv[3]==='study-preview'
const gallery='附录/鳌山近观.html'
const lensMap=new Map(['craft','closeups'].flatMap(name=>JSON.parse(readFileSync('art/cinema/'+name+'.json','utf8'))).map(q=>[q.id,q]))
assert.equal(lensMap.size,52)
const single=process.argv[3]==='probe'
const files=preview?[lab]:single?[book]:[book,...readdirSync(dir+'/附录').filter(a=>a.endsWith('.html')).map(a=>'附录/'+a)]
if(!preview&&!single)assert.deepEqual(new Set(files),new Set([book,gallery,lab,'附录/灯下环游.html','附录/作品与操作说明.html','附录/资产与授权.html','附录/汴京鳌山考据.html','附录/开放指南.html','附录/汴京上元纪事.html']))
const docs=new Map(),stats={type:'离线内容和脚本检查，未测 CSS',links:0,destinations:0,external:0,book:{},catalog:{},gallery:{},files}
const paths=new Set()
const entryIds=new Set(),views=new Set()
const listeners=[]
function openDoc(name){
  const text=readFileSync(resolve(dir,name),'utf8')
  const {document,window}=parseHTML(text)
  const $=query=>document.querySelector(query)
  const all=query=>Array.from(document.querySelectorAll(query))
  const location={href:new URL(name,base).href,hash:''}
  const history={replaceState(_a,_b,target){location.href=target;location.hash=''}}
  const fire=(el,event,options={})=>Object.assign(new window.Event(event,{bubbles:true,cancelable:true}),options)
  for(const dlg of all('dialog')){
    dlg.showModal=()=>{assert(!dlg.open);dlg.setAttribute('open','');dlg.open=true}
    dlg.close=()=>{dlg.removeAttribute('open');dlg.open=false;dlg.dispatchEvent(new window.Event('close'))}
  }
  const html=window.HTMLElement.prototype
  html.scrollIntoView=function(){this.__visited=true}
  html.getBoundingClientRect=function(){return {top:0,left:0,width:982,height:550}}
  window.scrollBy=()=>{}
  const rt={document,window,location,history,innerHeight:800,innerWidth:1280,requestAnimationFrame(fn){fn();return 1},console}
  function run(){
    for(const s of all('script:not([type]),script[type="text/javascript"]'))runInNewContext(s.textContent,rt,{filename:name,timeout:10000})
  }
  const ids=all('[id]').map(v=>v.id)
  assert.equal(new Set(ids).size,ids.length,'重复 ID '+name)
  docs.set(name,{name,ids,$,all,document,window,run,location,fire})
}
for(const f of files)openDoc(f)
if(docs.has(lab)){
  stats.study=checkStudy(docs.get(lab),preview)
  if(preview){console.log(stats.study);process.exit(0)}
}
for(const {name,all} of docs.values()){
  for(const el of all('[href],[src],[data-href],[data-view],[data-jump],[data-id][data-before],[data-id][data-after]')){
    for(const key of ['src','href','data-href','data-view','data-jump',...(el.hasAttribute('data-id')?['data-before','data-after']:[])]){
      const loc=el.getAttribute(key)
      if(!loc||loc.startsWith('data:'))continue
      const u=new URL(loc,new URL(name,base))
      assert(['file:','https:'].includes(u.protocol),loc)
      if(u.protocol==='https:'){
        assert.equal(el.localName,'a',loc)
        stats.external++
        continue
      }
      const path=fileURLToPath(u),ref=relative(dir,path)
      assert(!ref.startsWith('..'),loc)
      if(!paths.has(path)){assert(statSync(path).isFile()&&statSync(path).size>0,path);paths.add(path)}
      if(u.hash&&ref.endsWith('.mp4'))assert(/^#t=[0-9.]+$/.test(u.hash))
      else if(u.hash)assert(docs.get(ref)?.ids.includes(decodeURIComponent(u.hash.slice(1))),name+' 跳转到 '+loc)
      if(ref===viewer&&u.search){
        const id=u.searchParams.get('scene')||'song'
        const c=chapters[id],v=Number(u.searchParams.get('view')||0)
        assert(c&&c.views[v],loc)
        views.add(id+'-'+v)
        if(u.searchParams.has('detail')){
          const q=lensMap.get(u.searchParams.get('detail'))
          assert(q&&(q.scene||'song')===id&&q.index===v,loc)
          if(key==='data-jump'&&name===gallery){
            assert.equal(el.dataset.key,q.id)
            assert.equal(+el.dataset.f,q.frame)
            assert.equal(el.dataset.copy,q.caption)
          }
        }
        if(u.searchParams.has('walk')){
          assert(stops[id]?.[Number(u.searchParams.get('walk'))],loc)
          stats.walkLinks=(stats.walkLinks||0)+1
        }
        if(u.searchParams.has('entry')){
          const e=Number(u.searchParams.get('entry'))
          assert(c.entries[e])
          const title=el.closest('article')?.querySelector('h3')?.textContent
          assert.equal(title,c.entries[e][1])
          entryIds.add(id+'-'+e)
        }
      }
      stats.links++
    }
  }
}
const sourceCount=readFileSync('content/research/书目定位.tsv','utf8').trim().split('\n').length-1
const labelCount=Object.values(chapters).reduce((n,a)=>n+a.entries.length,0)
assert.equal(sourceCount,8)
assert.equal(labelCount,8)
stats.destinations=paths.size;stats.cameraLinks=views.size;stats.displayLabels=labelCount
if(docs.has(gallery)){
  const {run,$,all,window,fire,location}=docs.get(gallery)
  location.hash='#sg-spool'
  run()
  const box=$('#loupe')
  assert(box.open&&$('#visit').getAttribute('href').endsWith('detail=sg-spool'))
  $('#close').click()
  const photos=all('a[data-key]')
  assert.equal(photos.length,lensMap.size)
  assert.equal(new Set(photos.map(p=>p.dataset.key)).size,photos.length)
  assert.equal(new Set(photos.map(p=>p.href)).size,photos.length)
  const topics={}
  for(const tab of all('[data-pick]')){
    tab.click()
    const list=all('section:not([hidden]) [data-key]')
    assert(list.length&&list.every(p=>tab.dataset.pick==='all'||p.closest('section').dataset.topic===tab.dataset.pick))
    topics[tab.dataset.pick]=list.length
    for(const [n,p] of list.entries()){
      p.click()
      assert(box.open)
      assert.equal($('#plateTitle').textContent,p.querySelector('b').textContent)
      assert.equal($('#photo').getAttribute('src'),p.getAttribute('href'))
      assert.equal($('#file').getAttribute('href'),p.getAttribute('href'))
      assert.equal($('#visit').getAttribute('href'),p.dataset.jump)
      $('#prev').click()
      assert.equal($('#visit').getAttribute('href'),list[(n+list.length-1)%list.length].dataset.jump)
      $('#next').click();assert.equal($('#visit').getAttribute('href'),p.dataset.jump)
      $('#close').click();assert(!box.open)
    }
  }
  assert.equal(topics.all,52)
  assert.equal(Object.values(topics).reduce((a,b)=>a+b),104)
  $('#hero').click()
  assert(box.open&&$('#visit').getAttribute('href').endsWith('detail=sg-brooch'))
  window.dispatchEvent(fire(box,'keydown',{key:'ArrowRight'}))
  assert.equal($('#visit').getAttribute('href'),photos[2].dataset.jump)
  $('#close').click()
  stats.details={photos:photos.length,topics,keys:true,links:true,film:!!$('a.film')}
}
{
  const {run,$,all,window,fire}=docs.get(book)
  run()
  const query=$('#search')
  const result=words=>{
    query.value=words
    query.dispatchEvent(fire(query,'input'))
    const nodes=all('.toc:not([hidden])')
    return nodes.map(a=>a.getAttribute('href'))
  }
  assert.equal(result('').length,10)
  for(const [word,index] of [['轆轤',4],['辘轳',4],['十道 飞泉',3],['长竿',7],['无关内容',0],['机关 水',4],['木櫃',4],['草龙',6],['普贤',3],['门额',9],['北宋',5],['柳永',10]]){
    const r=result(word)
    if(index)assert(r.includes('#t'+index),JSON.stringify({word,r}))
    else assert.equal(r.length,0)
  }
  assert.deepEqual(result('鳌山'),result('鰲山'))
  result('')
  $('#night').click()
  assert($('body').classList.contains('dark'));$('#night').click()
  assert(!$('body').classList.contains('dark'))
  const photos=all('.enlarge img'),box=$('#plate')
  assert.equal(photos.length,11)
  for(const item of photos){
    item.parentElement.click()
    assert(box.open);assert.equal($('#legend').textContent,item.alt)
    assert($('#large').src===item.src)
    $('#done').click();assert(!box.open)
  }
  photos[0].parentElement.click()
  $('#prev').click();assert.equal($('#legend').textContent,photos.at(-1).alt)
  box.dispatchEvent(fire(box,'keydown',{key:'ArrowRight'}))
  assert.equal($('#legend').textContent,photos[0].alt)
  $('#zoom').click();assert(box.classList.contains('zoom'))
  $('#large').click();assert(!box.classList.contains('zoom'))
  $('#done').click()
  assert(!$('#large').hasAttribute('src'))
  stats.book={searches:14,topics:10,photos:photos.length,nightMode:true,keys:true}
}
if(!preview&&!single){
  const q=docs.get('附录/灯下环游.html')
  const seats=JSON.parse(q.$('#seats').textContent)
  assert.deepEqual(seats.map(a=>a.id),['street','water','trough'])
  assert(seats.every(a=>a.scene==='song'&&a.poses.length===4))
  stats.panoramas=seats.length
}
mkdirSync('data/qa/validation',{recursive:true})
writeFileSync('data/qa/validation/'+(process.argv[3]||'reading')+'.json',JSON.stringify(stats,null,2))
console.log(stats)

