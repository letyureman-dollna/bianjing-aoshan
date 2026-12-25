"""把可拆件、模型正投影与手记连起来。除渲染图之外不依赖编辑器或网络。"""
from pathlib import Path
import base64, csv, hashlib, io, json, subprocess, math, sys
from markdown_it import MarkdownIt
from bs4 import BeautifulSoup
root=Path(__file__).resolve().parents[1]
d=root/'delivery/模型'
proj=root/'data/qa/validation/exchange/projections'
read=lambda p:json.loads(p.read_text())
models={m['id']:m for m in read(d/'parts.json')['models']}
rec=read(root/'content/research/汴京鳌山考据.json')
notes={n['id']:n for n in rec['notes']}
sections={n['id']:n['title'] for n in rec['chronicle']}
index=io.StringIO()
tsv=csv.writer(index,delimiter='\t',lineterminator='\n')
tsv.writerow(['模型','分组','组名','节点','用途','三角面','X（米）','Y（米）','Z（米）','手记','纪事节名','考据题名','判断','手记参数','三维机位','出处编号','首条出处','原文定位','链接'])
for ident in ['Aoshan-White','Aoshan-Hoist']:
    m=models[ident]
    assert hashlib.sha256((d/m['file']).read_bytes()).hexdigest()==m['sha256']
    groups={g['folder']:g['zh'] for g in m['groups']}
    for p in m['parts']:
        tag=p['name'];folder=p['folder']
        key={'HoistBearings':'fork','BucketFork':'fork','Bucket':'fork','Bail':'fork','Palm_R':'fingers','Palm_L':'fingers'}.get(tag,p['note'])
        # 先保留 GLB 的关联手记。对装配件补充更具体的定位，区别组与节点。
        n=notes[key];e=n['evidence'][0];s=rec['sources'][e['source']]
        url='?view='+str(n['view'])+('&detail='+n['detail'] if 'detail' in n else '')
        purpose=('独立白模的辅助架，无文献依据' if tag in m['added'] else '共享灯体，单独放置' if tag.startswith('Lamp_') else
            '动作节点' if m['duration'] and tag in ['Bail','Bucket','StandingRope','BucketFork','Windlass','CisternWater'] else '静态构件')
        tsv.writerow([m['file'],folder,groups[folder],tag,purpose,p['triangles'],*p['origin'],key,sections[n['chapter']],n['topic'],n['kind'],'?note='+key+'&source=1',url,e['source'],s['title'],e['section'],s['url']])
assert len(index.getvalue().splitlines())==853
(d/'构件目录.tsv').write_text(index.getvalue(),encoding='utf-8-sig')
if '--index-only' in sys.argv:
    print('已写入 852 行关联目录');sys.exit()
s=read(proj/'scale.json')
assert s['sha256']==models['Aoshan-White']['sha256']
width,depth,height=s['all']['size']
short=s['core']['size'][1]
assert abs(width-65.25)<.01 and abs(short-34.56)<.01
def fig(name):
    key=proj/(name+'.webp')
    if not key.is_file() or (proj/(name+'.png')).stat().st_mtime>key.stat().st_mtime:
        subprocess.run(['cwebp','-quiet','-q','93','-alpha_q','100','-m','5',str(proj/(name+'.png')),'-o',str(key)],check=True)
    data=base64.b64encode(key.read_bytes()).decode()
    info=s['views'][name]
    front=name=='elevation'
    label='正立面' if front else '俯视图'
    w,h=info['pixels'];assert w==2160
    ox,oy=1080,30*info['vertical'][0]
    edgel,edger=ox+30*s['all']['lo'][0],ox+30*s['all']['hi'][0]
    ax=2 if front else 1
    top,bottom=[oy-30*s['all'][a][ax] for a in ['hi','lo']]
    half=(top+bottom)/2
    dimension=height if front else depth
    total=h+64
    desc='从御街望向灯山，屋脊与两边的长竿形成三个高点。左下橙色人形高 1.70 米。' if front else '图下方为御街，上方为提水架。青色虚线标示去掉围界与辅助架后的前界。'
    marker=f'''<path d="M{edgel} {top}v-32 m0 9 H{edger}m0 -9v32 M2064 {top}h37m-13 0V{bottom}m-24 0h37" stroke="#e1b379" fill="none" stroke-width="2.6"/>
    <text x="1080" y="{top-39}">{width:.2f} m</text>
    <text transform="translate(2125,{half})rotate(90)">{dimension:.2f} m</text>'''
    if front:
        marker+=f'''<path d="M55 {oy}H2058" stroke="#94acba" stroke-width="1.4"/>
          <g transform="translate(325 {oy})" fill="#ffbb67"><circle cy="-46.5" r="4.5"/>
          <path d="M-3-41Q-8-40-8-35L-9-21H-6L-5-33L-6-21L-5 0H-1L0-20L1 0H5L6-21L5-33L6-21H9L8-35Q8-40 3-41Z"/></g>
          <text x="220" y="{oy-20}">1.70 m</text>'''
    else:
        edge=oy-30*s['core']['lo'][1]
        marker+=f'''<path d="M105 {edge}H2050" stroke="#76c8c1" stroke-width="3" stroke-dasharray="13 10"/>
           <path d="M114 {top}h42m-21 0V{edge}m-21 0h42" stroke-width="2.5" fill="none" stroke="#76c8c1"/>
           <text class="sea" transform="translate(100,{(top+edge)/2})rotate(-90)">{short:.2f} m</text>
           <g transform="translate(1080 1550)"><path d="M0 140V0M-22 26L0 0L22 26" fill="none" stroke="#e2bc84" stroke-width="4"/>
           <text y="204">御街</text></g>
           <text x="1350" y="150">山后提水架</text>
           <path d="M1215 140H1120L1098 163" fill="none" stroke="#e2bc84" stroke-width="2"/>'''
    return f'''<figure><h3>{label} <small>　{desc}</small></h3>
    <svg xmlns="http://www.w3.org/2000/svg" aria-label="灯山{label}，模型米" role="img" viewBox="0 -24 2160 {total}">
      <defs><pattern width="150" height="150" x="30" y="{oy%150}" patternUnits="userSpaceOnUse" id="{name}Grid"><path d="M150 0H0V150" fill="none" stroke="#92adb233" stroke-width="2"/></pattern></defs>
      <rect width="2160" height="{h}" fill="url(#{name}Grid)"/>
      <image href="data:image/webp;base64,{data}" width="{w}" height="{h}"/>
      {marker}
      <path d="M120 {h-15}h300" stroke="#e2bc84" stroke-width="8"/><path d="M270 {h-15}h150" stroke="#81a8ba" stroke-width="8"/>
      <text x="517" y="{h-1}">10 m</text>
    </svg></figure>'''
body=MarkdownIt('commonmark',{'html':False}).render((root/'content/guide/模型使用.md').read_text())
panels=f'''<section><h2>从御街看灯山</h2>
<p>图中每格为 5 米，两幅图采用相同的横向比例。带围界时，模型外包宽 {width:.2f} 米、深 {depth:.2f} 米、高 {height:.2f} 米。隐藏御街围界与辅助架后，纵深缩为 {short:.2f} 米。图中取整至厘米，实际精度由模型决定。请勿据此推算宋代灯山的高度。</p>
{fig('elevation')}{fig('plan')}</section>'''
body=body.replace('<h2>空间、轴心和省略项</h2>',panels+'<h2>空间、轴心和省略项</h2>')
head='<nav><a download href="Aoshan-White.glb">白模 GLB ↓</a><a download href="Aoshan-Hoist.glb">机关 GLB ↓</a><a download href="构件目录.tsv">构件目录 ↓</a></nav>'
style="""
:root{color-scheme:dark;background:#0b1824;color:#d6d9d8;font:17px/1.95 "Songti SC","Noto Serif CJK SC",serif}
body{max-width:920px;margin:0 auto;padding:50px 6vw 80px}
h1,h2,h3{line-height:1.48;font-weight:500;color:#ffebc9;letter-spacing:.065em}
h1{font-size:clamp(32px,5vw,55px);margin:0 0 .5em}
h2{font-size:clamp(22px,3.3vw,32px);margin:1.65em 0 .7em}
h3{margin:0 0 24px;font-size:21px}
small{font:15px/1.8 system-ui,sans-serif;color:#b8c8ce;letter-spacing:0}
li{margin:12px 0}
ul,ol{padding-left:1.45em}
a,strong,li::marker{color:#eac28d}
a{text-decoration-thickness:1px;text-underline-offset:5px}
a:hover{color:white}
nav{border-block:1px solid #99bdd434;display:flex;flex-wrap:wrap;column-gap:32px;padding:12px 0;margin-top:24px;font:15px/2 system-ui}
code,strong{overflow-wrap:anywhere}
code{color:#e4c8a3;font-size:.88em}
strong{font-weight:600}
figure{background:#122839;margin:20px min(0px,520px - 49vw) 44px;padding:26px;break-inside:avoid}
svg{display:block;width:100%;height:auto}
text{font:36px/1 system-ui,sans-serif;text-anchor:middle;fill:#f0ca8e;paint-order:stroke;stroke:#122839;stroke-width:10;stroke-linejoin:round}
.sea{fill:#90d9d4}
@media(max-width:900px){figure{margin:22px -4vw;padding:13px}small{font-size:14px}nav{column-gap:20px}}
@media print{:root{background:white;color:#192a39;font-size:12pt}body{padding:0}h1,h2,h3,code,strong,li::marker{color:#553e23}nav{display:none}figure{margin:18px 0;padding:10px;print-color-adjust:exact;-webkit-print-color-adjust:exact}figure h3{color:white}}
"""
html=f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>汴京鳌山 · 模型与尺度</title><style>{style}</style></head>
<body><main>{body.replace('</p>','</p>'+head,1)}</main></body></html>'''
doc=BeautifulSoup(html,'html.parser')
assert len(doc.select('h1'))==1 and len(doc.select('svg image'))==2 and all((d/a['href']).is_file() for a in doc.select('a[href]'))
(d/'模型使用.html').write_text(html)
print('构件目录 852 行，模型与尺度',len(html))
