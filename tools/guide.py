"""把观灯与授权说明排成离线阅读页，保留同景机位链接。"""
from pathlib import Path
from html import escape
from markdown_it import MarkdownIt
from bs4 import BeautifulSoup
from urllib.parse import unquote, urlsplit
import sys
from catalog import ROOT,CREST

draft='--draft' in sys.argv
out=(ROOT/'data/qa/song/guide' if draft else ROOT/'delivery')/'附录'
out.mkdir(parents=True,exist_ok=True)
style="""
:root{background:#08131e;color:#e2dbcb;color-scheme:dark;font:18px/1.96 'Songti SC','Noto Serif CJK SC',serif}
*{box-sizing:border-box}
body{margin:0 auto;max-width:930px;padding:0 5vw 80px}
a{color:#f3cc91;text-underline-offset:.24em;text-decoration-color:#825d39}
a:hover,a:focus-visible{color:#fff4df}
header,footer{padding:26px 0 18px;display:flex;justify-content:space-between;align-items:center;font-size:16px;letter-spacing:.14em}
header a{display:inline-flex;align-items:center;text-decoration:none;gap:14px}
header svg{width:29px;fill:none;stroke:currentColor}
aside{margin:1.3em 0 .6em;font-size:15px;color:#edc992;letter-spacing:.18em}
main img{display:block;max-width:100%;margin:1.5em 0 2.2em}
h1,h2{font-weight:500;color:#fff0d3;letter-spacing:.12em;line-height:1.29}
h1{margin:.25em 0 .53em;font-size:clamp(36px,6.2vw,63px)}
h2{font-size:clamp(24px,3.5vw,32px);margin:1.84em 0 .7em}
p,li{margin:.78em 0}
ol,ul{padding:0 0 0 1.5em}
li::marker{color:#e2af6e}
strong{color:#fff0d7;font-weight:600}
code{font-size:.8em;overflow-wrap:anywhere}
blockquote{margin:1.1em 0;padding:.2em 1.3em;border-left:2px solid #aa8050;background:#101e2a;color:#f6ddaf}
h3{font-size:1.25em;color:#fff1d7;line-height:1.65;margin:2.25em 0 .9em;font-weight:500}
nav{display:flex;flex-wrap:wrap;gap:6px 22px;border-block:1px solid #ad916955;margin:1.6em 0 0;padding:16px 0;font-size:16px}
nav a{text-decoration:none}
nav a:hover{text-decoration:underline}
tr{vertical-align:top}
th,td{border-bottom:1px solid #e9c59244;padding:.72em .7em .72em 0;text-align:left}
th{color:#e9c592}
th:first-child{width:23%}
table{border-collapse:collapse;line-height:1.7;font-size:.94em}
h2,h3{scroll-margin-top:1.2rem;break-after:avoid}
blockquote,tr{break-inside:avoid}
@media(max-width:650px){table,tbody,tr,td{display:block}thead{display:none}tr{padding:.65em 0;border-bottom:1px solid #e9c59244}td{padding:.18em 0;border:0}td:first-child{color:#e9c592}td::before{content:attr(data-label) "　";color:#ad9676;font-size:.84em}h1{font-size:31px}blockquote{padding:.2em 1em}}
@media(max-width:600px){:root{font-size:16px}body{padding:0 6vw 46px}header,footer{font-size:14px}}
@media print{:root{color:#222;background:white}a,h1,h2,strong,aside{color:#542e12}header,footer{display:none}li{break-inside:avoid}}
"""
pages={}
for n,name in enumerate(['作品与操作说明','资产与授权']):
    md=(ROOT/'content/guide'/(name+'.md')).read_text()
    body=MarkdownIt('commonmark',{'html':False}).render(md)
    if not n:body=body.replace('<h2>从山前走到山后</h2>','<img src="../viewer/stills/song.webp" alt="从御街看双龙和灯山三门" width="1920" style="height:auto"><h2>从山前走到山后</h2>')
    html=f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{escape(name)} · 汴京鳌山</title>
<style>{style}</style></head><body id="top">
<header><a href="../上元灯录.html">{CREST}上元灯录</a><a href="../上元灯录.html">观灯　↗</a></header>
<main><aside>北宋　宣和年间</aside>{body}</main>
<footer><a href="作品与操作说明.html">观灯指南</a><a href="#top">回卷首 ↑</a></footer></body></html>"""
    doc=BeautifulSoup(html,'html.parser')
    assert len(doc.select('h1'))==1
    pages[out/(name+'.html')]=(html,doc)

# 手记和指南可随资料包单独转交，不依赖三维网页、词库或网络。
for name,source,caption in [
        ('汴京鳌山考据','research/汴京鳌山考据.md','北宋汴京　·　灯山考据'),
        ('开放指南','guide/中国传统文化数字资产开放指南.md','数字资产　·　策划与发布')]:
    content=(ROOT/'content'/source).read_text()
    doc=BeautifulSoup(MarkdownIt('commonmark',{'html':False}).enable('table').render(content),'html.parser')
    toc=[]
    for i,h in enumerate(doc.select('h2'),1):
        h['id']='chapter-'+str(i)
        toc.append(f'<a href="#{h["id"]}">{escape(h.get_text())}</a>')
    for t in doc.select('table'):
        labels=[th.get_text() for th in t.select('thead th')]
        for r in t.select('tbody tr'):
            for el,label in zip(r.select('td'),labels):el['data-label']=label
    if name=='汴京鳌山考据':
        import json
        notes=json.loads((ROOT/'content/research/汴京鳌山考据.json').read_text())['notes']
        assert len(doc.select('h3'))==len(notes)==18 and len(doc.select('blockquote'))==31
        for h,n in zip(doc.select('h3'),notes):
            assert n['topic'] in h.get_text()
            h['id']=n['id']
    else:assert len(doc.select('table'))==3
    doc.h1.insert_after(BeautifulSoup('<nav aria-label="篇目">'+''.join(toc)+'</nav>','html.parser'))
    html=f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{escape(name)} · 汴京鳌山</title>
<style>{style}</style></head><body id="top">
<main><aside>{caption}</aside>{doc}</main><footer><a href="#top">回卷首 ↑</a></footer></body></html>"""
    pages[out/(name+'.html')]=(html,BeautifulSoup(html,'html.parser'))

# 首次构建时按本轮实际生成的目标核对，检查通过后统一写入。
for html,doc in pages.values():
    if not draft:
        for item in doc.select('[href],[src]'):
            url=urlsplit(item.get('href') or item['src'])
            if url.scheme=='https' or not url.path:continue
            file=(out/unquote(url.path)).resolve()
            assert file.is_relative_to(ROOT/'delivery') and (file.is_file() or file in pages),file
for target,(html,doc) in pages.items():
    target.write_text(html)
    print(target.stem,len(doc.select('[href]')),'处链接')

