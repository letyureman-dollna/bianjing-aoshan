// 每个资源按需从 HTML 的非执行数据块中取出，完全脱离文件服务器。
import {build} from 'esbuild'
import {gzipSync} from 'node:zlib'
import {readFile,readdir,writeFile,mkdir,stat,rename} from 'node:fs/promises'
import {execFileSync} from 'node:child_process'
import {basename,extname} from 'node:path'
import {fileURLToPath} from 'node:url'
process.chdir(fileURLToPath(new URL('../',import.meta.url)))
const draft=process.argv.includes('--draft')
const to=draft?'data/qa/validation/测试离线.html':'delivery/上元灯录.html'
const files={'.glb':'model/gltf-binary','.json':'application/json','.irr':'application/octet-stream','.webp':'image/webp','.jpg':'image/jpeg','.hdr':'application/octet-stream'}
const heads={song:'正观'}
await mkdir('public/stills',{recursive:true})
await mkdir('data/qa/validation',{recursive:true})
await mkdir('delivery',{recursive:true})
for(const [id,name] of Object.entries(heads)){
  const full=`delivery/stills/${id}-${name}.png`
  const f=draft&&!await stat(full).catch(()=>false)?`data/qa/${id}-${name}.png`:full
  const dest='public/stills/'+id+'.webp'
  if(!await stat(f).catch(()=>false)){
    if(await stat(dest).catch(()=>false))continue
    throw Error('缺少 '+id+' 的封面图，需提供 '+dest+' 或 '+full)
  }
  if(!await stat(dest).catch(()=>false)||(await stat(dest)).mtimeMs<(await stat(f)).mtimeMs||!draft)
    execFileSync('cwebp',['-quiet',f,'-resize','1920','0','-q','89','-m','5','-o',dest])
}
const compile=async key=>(await build({entryPoints:['src/'+key+'.js'],format:'iife',bundle:true,minify:true,charset:'utf8',write:false,platform:'browser',target:['es2022'],legalComments:'inline'})).outputFiles[0].text
const [entry,js]=await Promise.all(['entry','main'].map(compile))
let css=await readFile('src/viewer.css','utf8')
for(const key of ['fonts/shangyuan.woff2','fonts/bianjing.woff2','stills/song.webp']){
  const type=key.endsWith('woff2')?'font/woff2':'image/webp'
  css=css.replaceAll('/'+key,'data:'+type+';base64,'+await readFile('public/'+key,'base64'))
}
const licenses=[]
for(const k of (await readdir('delivery/licenses')).sort())if(k.endsWith('.txt'))licenses.push('## '+basename(k,'.txt')+'\n'+await readFile('delivery/licenses/'+k,'utf8'))
const scriptSafe=s=>s.replace(/<\/script/gi,'<\\/script')
const chunks=[],meta=[]
for(const dir of ['stills','textures','models']){
  for(const file of (await readdir('public/'+dir)).sort()){
    const ext=extname(file)
    if(!files[ext]||file==='kit.json')continue
    const name=dir+'/'+file,buf=await readFile('public/'+name)
    let body=buf,gzip=false
    if(['.json','.irr','.glb','.hdr'].includes(ext)){
      const zipped=gzipSync(buf,{level:9})
      if(zipped.length<buf.length*.976){gzip=true;body=zipped}
    }
    meta.push({name,type:files[ext],gzip,bytes:buf.byteLength,size:body.byteLength})
    chunks.push(`<script type="application/octet-stream" id="asset${chunks.length}">${body.toString('base64')}</script>`)
  }
}
const bootstrap=`
  ;(async()=>{
    const assets=${JSON.stringify(meta)}
    await window.lanternGate.requested
    const files=window.__files=Object.create(null)
    for(const [i,v] of assets.entries()){
      const block=document.getElementById('asset'+i)
      const text=block.textContent
      block.remove()
      let out
      if(Uint8Array.fromBase64)out=Uint8Array.fromBase64(text)
      else{
        const bina=atob(text)
        out=new Uint8Array(bina.length)
        for(let k=0;k<out.length;k++)out[k]=bina.charCodeAt(k)
      }
      let blob=new Blob([out],{type:v.type})
      if(v.gzip){
        if(!('DecompressionStream' in window))throw Error('请使用新版 Safari、Chrome 或 Edge 打开此文件。')
        const stream=blob.stream().pipeThrough(new DecompressionStream('gzip'))
        blob=new Blob([await new Response(stream).arrayBuffer()],{type:v.type})
      }
      if(blob.size!==v.bytes)throw Error('文件未完整复制，请重新拷贝离线网页。')
      files[v.name]=URL.createObjectURL(blob)
      window.lanternGate.progress('场景 '+(i+1)+' / '+assets.length)
    }
    ${js}
  })().catch(e=>{window.lanternGate.fail(e.message);console.error(e);window.faults=[e.message]})
`
const html=(await readFile('index.html','utf8')).replace('<link rel="stylesheet" href="./src/viewer.css">',()=>`<style>${css}</style>`)
 .replace('<script type="module" src="./src/entry.js"></script>',()=>`<script id="entry-script" type="text/javascript">${scriptSafe(entry)}</script>`)
 .replace('<script type="module" src="./src/main.js"></script>',()=>`<script type="text/plain" id="licenses">${scriptSafe(licenses.join('\n\n'))}</script>
${chunks.join('\n')}
<script>${scriptSafe(bootstrap)}</script>`)
await writeFile(to+'.tmp',html)
await rename(to+'.tmp',to)
await writeFile('data/qa/validation/'+(draft?'trial':'single')+'-manifest.json',JSON.stringify(meta,null,2))
console.log(to,meta.length,'assets',((await stat(to)).size/1048576).toFixed(2),'MiB')

