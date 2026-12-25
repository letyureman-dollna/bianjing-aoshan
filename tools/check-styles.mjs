// 交付物的静态检查。核对样式解析、相对路径和所附字体覆盖率，不启动浏览器。
import {transform} from 'esbuild'
import postcss from 'postcss'
import {parseHTML} from 'linkedom'
import {execFileSync} from 'node:child_process'
import assert from 'node:assert/strict'
import {existsSync,readFileSync,readdirSync,writeFileSync} from 'node:fs'
import {join,resolve,dirname,relative} from 'node:path'
import {fileURLToPath} from 'node:url'
import {viewerText} from './viewer-text.mjs'
const root=fileURLToPath(new URL('../',import.meta.url))
process.chdir(root)
const dir=resolve(process.argv[2]||'delivery')
const report=process.argv[3]||'styles'
const htmlFiles=path=>readdirSync(path,{withFileTypes:true}).flatMap(entry=>{
  if(entry.name.startsWith('.'))return []
  const full=join(path,entry.name)
  if(entry.isDirectory())return htmlFiles(full)
  return entry.isFile()&&entry.name.endsWith('.html')?[full]:[]
})
function local(url,file){
  assert(!url.match(/^(?:[a-z]+:|\/)/i),'非相对引用 '+url.slice(0,140))
  const path=resolve(dirname(file),decodeURI(url.split(/[?#]/,1)[0]))
  assert(!relative(dir,path).startsWith('..')&&existsSync(path),'路径失效 '+url.slice(0,140))
  return path
}
const pages={}
const captions=viewerText()
for(const path of htmlFiles(dir)){
  const key=relative(dir,path)
  const html=readFileSync(path,'utf8')
  const noScript=html.replace(/<script\b[^>]*>[\s\S]*?<\/script>/gi,'')
  const {document}=parseHTML(noScript)
  const meta={rules:0,properties:0,media:0,local:0,embedded:0,fonts:[]}
  assert(document.querySelector('meta[name="viewport"]'),key)
  const styles=[...document.querySelectorAll('style')].map(n=>[path,n.textContent])
  for(const n of document.querySelectorAll('link[rel="stylesheet"]')){
    const p=local(n.getAttribute('href'),path)
    styles.push([p,readFileSync(p,'utf8')])
  }
  assert(styles.length,key)
  const dynamic=key==='上元灯录.html'||key==='viewer/index.html'
    ?captions
    :''
  const chars=[...new Set(Array.from(document.body.textContent+dynamic).filter(s=>/\p{Unified_Ideograph}/u.test(s)))].join('')
  const known=new Set()
  for(const [file,body] of styles){
    const run=await transform(body,{loader:'css',sourcefile:key,logLevel:'silent',target:['chrome116','safari17','firefox124']})
    assert.equal(run.warnings.length,0,JSON.stringify(run.warnings.map(x=>[x.text,x.location?.line])))
    const css=postcss.parse(body,{from:file})
    css.walkRules(()=>meta.rules++)
    css.walkAtRules(rule=>{
      if(rule.name==='media')meta.media++
      assert.notEqual(rule.name,'import')
    })
    css.walkDecls(d=>{
      meta.properties++
      for(const cap of d.value.matchAll(/url\(\s*(?:"([^"]*)"|'([^']*)'|([^)]*?))\s*\)/gi)){
        const url=cap[1]||cap[2]||cap[3]||''
        if(url.startsWith('#'))continue
        let buf
        if(url.startsWith('data:')){
          meta.embedded++
          if(d.prop==='src'&&/font/.test(url.slice(0,55)))buf=Buffer.from(url.slice(url.indexOf(',')+1),'base64')
        }else{
          meta.local++
          const p=local(url,file)
          if(d.prop==='src'&&p.endsWith('.woff2'))buf=readFileSync(p)
        }
        if(buf){
          assert.equal(buf.toString('ascii',0,4),'wOF2',key)
          const detail=JSON.parse(execFileSync('python3',['-c',fontCheck(),chars],{input:buf,encoding:'utf8'}))
          meta.fonts.push(detail)
          for(const c of chars)if(!detail.missing.includes(c))known.add(c)
        }
      }
    })
  }
  if(meta.fonts.length){
    const missing=Array.from(chars).filter(c=>!known.has(c))
    assert.deepEqual(missing,[],key+' '+missing.join(''))
  }
  assert(meta.rules>5&&meta.properties>12,key)
  pages[key]=meta
  console.log(key,meta.rules,'条规则',meta.media,'组媒体查询',meta.fonts.map(e=>e.family+' '+(e.length-e.missing.length)+'/'+e.length).join(' '))
}
function fontCheck(){
  return 'from fontTools.ttLib import TTFont\nimport sys,io,json\nf=TTFont(io.BytesIO(sys.stdin.buffer.read()))\ntext=sys.argv[1]\ncm=f.getBestCmap()\nprint(json.dumps(dict(family=f["name"].getDebugName(1),length=len(text),missing=[c for c in text if ord(c) not in cm])))'
}
const stats={pages:Object.keys(pages).length,rules:Object.values(pages).reduce((n,p)=>n+p.rules,0),visualLayout:false,documents:pages}
writeFileSync('data/qa/validation/'+report+'.json',JSON.stringify(stats,null,2)+'\n')
console.log('样式与字体静态核对',stats.pages,'页',stats.rules,'条规则')

