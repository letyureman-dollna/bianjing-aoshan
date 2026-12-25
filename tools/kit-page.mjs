// 将两个可交换 GLB、许可和查看器内嵌到同一个离线网页。
import {build} from 'esbuild'
import {gzipSync} from 'node:zlib'
import {readFile,writeFile,stat} from 'node:fs/promises'
import {fileURLToPath} from 'node:url'
import {createHash} from 'node:crypto'
import {strict as assert} from 'node:assert'

process.chdir(fileURLToPath(new URL('../',import.meta.url)))
const dir=process.argv[2]||'delivery/模型'
const {models}=JSON.parse(await readFile(dir+'/parts.json','utf8'))
const assets=[]
for(const {file,sha256,id} of models){
  const bytes=await readFile(dir+'/'+file)
  assert.equal(createHash('sha256').update(bytes).digest('hex'),sha256)
  assets.push(`<script type="application/octet-stream" id="${id}">${gzipSync(bytes,{level:9}).toString('base64')}</script>`)
}
const code=(await build({entryPoints:['tools/kit-view.js'],bundle:true,format:'iife',charset:'utf8',target:'es2022',platform:'browser',minify:true,write:false,legalComments:'inline'})).outputFiles[0].text
const css=await readFile('tools/kit-view.css','utf8')
const safe=text=>text.replace(/<\/script/gi,'<\\/script')
const license=await readFile('delivery/licenses/ThreeJS-MIT.txt','utf8')
const html=`<!doctype html><html lang="zh-CN"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>汴京鳌山 · 构件查看器</title><link rel="icon" href="data:,">
<style>${css}</style></head>
<body>
<header>
  <h1>汴京鳌山 <span>构件查看器</span></h1>
  <nav aria-label="选模型"><button id="white" aria-pressed="true">灯山白模</button><button id="hoist" aria-pressed="false">提水机关</button></nav>
  <button id="download" disabled>下载 GLB</button>
</header>
<main>
  <section id="space" aria-label="模型预览">
    <canvas tabindex="0" aria-label="三维模型。拖动旋转，滚轮缩放，按 Home 复位"></canvas>
    <div id="tag"></div>
    <button id="reset">复位视角</button>
    <div id="playback" hidden>
      <button id="play">播放</button>
      <input aria-label="提水机关动画时间" type="range" id="time" step="0.001" min="0" max="16" value="0">
      <output id="readout" for="time"></output>
    </div>
    <div id="problem" role="alert" hidden></div>
  </section>
  <aside>
    <div class="partsTop"><h2 id="label">灯山白模</h2><p id="counts"></p></div>
    <nav id="parts" aria-label="单独查看或恢复全部"></nav>
    <article aria-live="polite">
      <h3 id="title"></h3><p id="explain"></p>
      <blockquote id="quote"></blockquote><a id="source" target="_blank" rel="noopener noreferrer"></a>
      <p id="limits"></p>
    </article>
  </aside>
</main>
<footer><span id="statistics"></span><span>拖动旋转　滚轮缩放　按 Home 复位</span></footer>
<script type="text/plain" id="license">${safe(license)}</script>
${assets.join('\n')}
<script>${safe(code)}</script></body></html>`
const page=dir+'/构件查看器.html'
await writeFile(page,html)
console.log(page,(await stat(page)).size)
