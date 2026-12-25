"""组装离线球面观灯页。反向投影完全在本机执行，图片通过数据块内嵌。"""
from pathlib import Path
import subprocess as sp,sys,json,base64,hashlib,re
from html import escape
from shutil import copy2
from catalog import ROOT,CREST,CHAPTERS
folder=ROOT/'data/qa/panorama'
script=ROOT/'tools'
def data(buf):return base64.b64encode(buf).decode('ascii')
def jpeg(buf):return 'data:image/jpeg;base64,'+data(buf)
def bundle():
    plan="""import {build} from 'esbuild'
let result=await build({entryPoints:['tools/roam.js'],bundle:true,write:false,format:'iife',platform:'browser',target:['es2021'],charset:'utf8',minify:true,legalComments:'inline'})
process.stdout.write(result.outputFiles[0].contents)"""
    return sp.check_output(['node','--input-type=module','-e',plan],cwd=ROOT).decode('utf8').replace('</script','<\\/script')
icons={
'reset':'<path d="M3.8 11a8.3 8.3 0 1 1 2 6.8M3 4.8V11h6.1"/><circle cx="12" cy="12" r="1.9"/>',
'zoom':'<path d="M6 12h12M12 6v12"/>',
'out':'<path d="M6 12h12"/>',
'eye':'<path d="M1.7 12Q12-2.1 22.3 12 12 26.1 1.7 12Z"/><circle cx="12" cy="12" r="3.12"/>',
'expand':'<path d="M9 4H4v5m11-5h5v5M4 15v5h5m11-5v5h-5"/>',
'download':'<path d="M12 3v12m-5-5 5 5 5-5M4 16v4h16v-4"/>',
'rotate':'<path d="M9.25 6.9C4.8 7.45 2 9.42 2 12c0 2.91 4.48 5.2 10 5.2s10-2.29 10-5.2c0-2.64-3.12-4.83-8.42-5.2m2.95-3.1-3.29 3.08 3.16 3.56"/>',
'photo':'<path d="M3 7h4l1.8-3h6.4L17 7h4v12H3Z"/><circle cx="12" cy="12.5" r="3.43"/>',
'help':'<circle cx="12" cy="12" r="9"/><path d="M9.4 8.65a2.74 2.74 0 1 1 4.22 2.35C12.9 11.48 12 12 12 13.73m0 2.61v.15"/>'
}
def icon(name):
    return f'<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linejoin="round" stroke-linecap="round" stroke-width="1.58">{icons[name]}</svg>'
def btn(name,label,hot='',text='',extra=''):
    title=label+('（'+hot+'）' if hot else '')
    return f'<button type="button" id="{name}" class="tool" aria-label="{label}" title="{title}" {extra}>{icon(name)}{("<span>"+text+"</span>") if text else ""}</button>'
def make(home=ROOT/'delivery',compact=False,draft=False):
    src=folder/('test' if draft else 'exports')
    dest=home/'附录';dest.mkdir(parents=True,exist_ok=True)
    seats=json.loads((ROOT/'art/cinema/panoramas.json').read_text())
    assert len(seats)==3 and len(set(s['id'] for s in seats))==len(seats)
    sheets=[];nav=[];links=[];reviews={}
    for i,s in enumerate(seats):
        key=s['id']
        meta=json.loads((src/(key+'.json')).read_text())
        assert meta['scene']==s
        assert len(s['poses'])==4
        def file(tag):
            b=(src/(key+'-'+tag+'.jpg')).read_bytes()
            assert hashlib.sha256(b).hexdigest()==meta['files'][tag]['sha256']
            return b
        large='mini' if compact else 'full'
        s.update(w=meta['files'][large]['width'],low=meta['files']['low']['width'],frame=meta['source']['frame'])
        reviews[key]=[s['w'],s['low'],s['frame']]
        nav.append(f'''<a class="seat" id="{key}" href="#{key}" data-stop="{i}" aria-label="{s['place']} · {s['name']}" aria-current="{'location' if not i else 'false'}"><img width="416" height="234" src="{jpeg(file("thumb"))}" alt=""><span><small>0{i+1}　{s['place']}</small><b>{s["short"]}</b></span></a>''')
        for k,tag in [('poster','poster'),('small','low'),('large',large)]:
            sheets.append(f'<script type="application/octet-stream" id="{k}-{key}">{data(file(tag))}</script>')
        for j,(name,yaw,pitch,fov,topic,v,body) in enumerate(s['poses']):
            assert CHAPTERS[s['scene']]['views'][v] and 1<=topic<=10 and 10<fov<90
            links.append(f'''<div id="link-{i}-{j}" hidden><a href="../上元灯录.html?scene={s['scene']}&amp;view={v}">去三维现场 <span>↗</span></a><a href="../上元灯山史料核查.html#t{topic}">读史料 <span>↗</span></a></div>''')
    default=seats[0];width=default['w']
    js=bundle();css=(script/'roam.css').read_text()
    licence=(ROOT/'delivery/licenses/ThreeJS-MIT.txt').read_text()
    page=f'''<!doctype html><html lang="zh-CN"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><meta name="color-scheme" content="dark">
<title>灯下环游 · 上元灯录</title><style>{css}</style></head>
<body>
<main id="room" aria-label="灯下环游">
<section id="field" aria-label="可转向的静帧全景">
  <div id="background"></div>
  <canvas id="sphere" aria-label="拖动转身，滚轮缩放，方向键环视" tabindex="0"></canvas>
  <header>
    <a class="brand" href="../上元灯录.html">{CREST}<span>上元灯录</span></a>
    <div id="wordmark"><span>灯下环游</span><small>360°　静帧</small></div>
    <div class="topTools">
      {btn('help','环游说明','?')}
      {btn('photo','保存当前视野','S','取景')}
      {btn('download','保存等距柱状全景图','','全景原图')}
      {btn('eye','隐去界面','H')}
      {btn('expand','全屏','F')}
    </div>
  </header>
  <p id="message" hidden role="status"></p>
  <div class="actions">
    {btn('rotate','自动环视','空格','','aria-pressed="false"')}
    {btn('reset','回正','Home')}
    {btn('zoom','放大','+')}
    {btn('out','缩小','−')}
  </div>
  <section class="caption" aria-label="取景与导读">
   <div class="detail">
     <p id="at"></p>
     <h1 id="name">{default['name']}</h1>
     <p id="copy" aria-live="polite"></p>
     <div id="refs">{''.join(links)}</div>
   </div>
   <div class="positions">
     <div id="look" role="group" aria-label="转向细节"><button data-pose="0"></button><button data-pose="1"></button><button data-pose="2"></button><button data-pose="3"></button></div>
     <div class="instruction"><span id="readout"></span><span id="guide">拖动环视　滚轮缩放　双击回正</span></div>
   </div>
  </section>
  <button id="show" hidden aria-label="显示界面">{icon('eye')}</button>
</section>
<nav id="route" aria-label="选择全景位置">{''.join(nav)}</nav>
</main>
<dialog id="info"><form method="dialog"><button id="close" aria-label="关闭说明" autofocus>×</button></form>
  <small>上元灯录　／　定点全景</small><h2>灯下环游</h2>
  <p>三幅球面静帧分别取自御街、文殊像前和山后水槽。拖动画面转身或抬头，从下方缩略图换位置。要看飞泉和辘轳如何运转，请用“去三维现场”。</p>
  <p>先试画面下方的 4 个取景方向。拖动可接管视线，滑动滚轮或双指开合缩放。双击回正。环形箭头会自动带你转身。</p>
  <dl>
   <dt>← ↑ ↓ →</dt><dd>环视，按住 Shift 加快</dd>
   <dt>1 – 3</dt><dd>直达位置</dd>
   <dt>＋　−　Home</dt><dd>放大、缩小、回正</dd>
   <dt>空格　H　F</dt><dd>自动环视、隐去界面、全屏</dd>
   <dt>S</dt><dd>保存当前视野，不含界面</dd>
  </dl>
  <p>本版原图为 {width:,} × {width//2:,} 像素的等距柱状 JPEG。保存后可在支持球面照片的设备中观看。页面先显示小图，随后加载设备能显示的精度。</p>
  <p>使用 Blender Cycles 渲染与 Three.js 投影。街巷、人群、高处机位与水纹由本作推演。月亮方位服务于取景。</p>
  <div class="foot"><a href="../上元灯山史料核查.html">查阅史料 ↗</a><a href="../上元灯录.html">回到汴京鳌山 ↗</a></div>
</dialog>
<noscript>请在支持 JavaScript 的浏览器中打开此全景页。</noscript>
<script type="application/json" id="seats">{json.dumps(seats,ensure_ascii=False,separators=(',',':'))}</script>
<script type="text/plain" id="threeLicense">{licence}</script>
{''.join(sheets)}
<script>{js}</script></body></html>'''
    to=dest/'灯下环游.html';to.write_text(page)
    print(to.name,'便携' if compact else '完整',to.stat().st_size,reviews)
if __name__=='__main__':
    draft='draft' in sys.argv
    make(folder/'viewer' if draft else ROOT/'delivery',False,draft)

