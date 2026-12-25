"""用同一份纪事与古籍节录排出图文版和带出处的文字版。"""
from pathlib import Path
from html import escape as e
from base64 import b64encode
import json,re
from bs4 import BeautifulSoup
base=Path(__file__).resolve().parents[1]
d=base/'delivery/附录'
out=base/'content/story'
out.mkdir(exist_ok=True,parents=True)
q=json.loads((base/'content/research/汴京鳌山考据.json').read_text())
notes=q['chronicle'];name=q['work']
groups=list(dict.fromkeys(n['group'] for n in notes))
css="""
:root{background:#0b1722;color:#eee1cb;font:clamp(17px,1.5vw,21px)/2.07 "Songti SC","Noto Serif CJK SC","Songti TC",serif;letter-spacing:.044em}
*{box-sizing:border-box}
body,h1,h2,h3,p,figure{margin:0}
header{width:100%;position:relative;min-height:238px;height:clamp(245px,42vh,580px);display:flex;align-items:center;background:#08111a;isolation:isolate}
header img{width:100%;height:100%;position:absolute;inset:0;object-fit:cover;object-position:center 55%;z-index:-2}
header:after{content:"";position:absolute;inset:0;z-index:-1;background:linear-gradient(0deg,#0b1722,transparent 45%),linear-gradient(90deg,#06101ed6,transparent 66%)}
header div{margin-left:max(6vw,50vw - 530px);text-shadow:0 1px 8px #010d14}
h1{font-size:clamp(48px,6.3vw,98px);font-weight:500;line-height:1.4;color:#ffe6b2;letter-spacing:.15em}
small,nav,footer{font:15px/1.76 "Songti SC","Noto Serif CJK SC",serif;color:#d7bb8f;letter-spacing:.11em}
nav,main,footer{width:min(88%,720px);margin:0 auto}
nav,footer{display:flex;gap:10px;align-items:center;justify-content:space-between;padding:18px 0;border-bottom:1px solid #d2af703b}
nav a,footer a{color:inherit;white-space:nowrap;text-underline-offset:6px;text-decoration-color:#b78a50a3}
h2,h3{color:#f9ddb2;font-weight:500}
h2{font-size:1.63em;margin:2.8em 0 1.15em;letter-spacing:.22em;scroll-margin-top:1em;line-height:1.65}
h2:before{content:attr(data-no);font-size:14px;line-height:1;padding:.38em .52em;background:#8c321e;color:#ffe5b1;margin-right:1.35em;vertical-align:middle;letter-spacing:.16em;white-space:nowrap}
h2:first-child{margin-top:1.55em}
h3{margin:2.6em 0 .62em;font-size:1.15em;letter-spacing:.11em;line-height:1.6}
h2+section h3{margin-top:0}
b{font:italic .76em Georgia,serif;color:#c39660;letter-spacing:.05em;margin-right:.9em}
p{margin:.8em 0;text-wrap:pretty}
figure{margin:2.3em 0 2.8em}
figure img{display:block;width:100%;height:auto}
section:last-child p:last-of-type{margin-top:1.8em;color:#f1ca8d;font-size:1.14em}
footer{margin:5em auto;border-top:1px solid #d2af703b;border-bottom:0;color:#b7aca0;letter-spacing:.02em}
@media(max-width:590px){:root{line-height:1.92}header{height:33vh}header div{margin-top:2.6em}h1{font-size:clamp(31px,8.6vw,43px)}small,nav{font-size:13px;letter-spacing:.04em}footer{font-size:13px}h2{font-size:1.4em}}
details{color:#c8bca7;font-size:.76em;line-height:1.7;margin-top:1.35em}
summary{cursor:pointer;display:flex;align-items:center;gap:10px;letter-spacing:.03em;list-style:none;padding:.64em 0;border-top:1px solid #cbad743d}
summary::-webkit-details-marker{display:none}
summary:before{content:"原书";color:#edc384;white-space:nowrap}
summary:after{content:"＋";margin-left:auto}
details[open] summary:after{content:"−"}
summary:hover,details[open] summary,blockquote a:hover{color:#ffe8b8}
blockquote{margin:1.35em 0;padding:0 0 0 1.2em;color:#ead9b8;border-left:1px solid #ca9653;font-size:1.06em;line-height:1.93}
blockquote cite{font-size:.84em;display:block;margin-top:.68em;font-style:normal}
blockquote a{color:#d0bd9d;text-underline-offset:5px}
figcaption{font-size:.74em;letter-spacing:.015em;line-height:1.8;margin-top:.7em;color:#aebdc9}
.excerpt{color:#ffdc9e}
@media(max-width:462px){nav{gap:4px;font-size:clamp(11px,3.25vw,14px)}footer{align-items:flex-end}h1{letter-spacing:.09em}}
@media print{:root{background:white;font-size:12pt;color:#222}header{height:auto;min-height:0}header img,header:after,nav,footer a{display:none}header div{margin:0;text-shadow:none}h1,h2,h3,small,.excerpt,summary,blockquote,blockquote a,figcaption,section:last-child p:last-of-type{color:#442d18}h2,h3{break-after:avoid}h2:not(:first-child){break-before:page}section,figure{break-inside:avoid}footer{margin:1.8em auto}figure img{max-width:380pt;margin:0 auto}}
"""
def img(path,label,w):
    data=b64encode(path.read_bytes()).decode()
    return f'<img src="data:image/webp;base64,{data}" alt="{e(label)}" width="{w}" height="{w*9//16}">'
plates={
    'winter':('御街','从御街望向灯山。山棚立在宫前，北面正对宣德楼。'),
    'colour':('门额','正中门额与三门上方的金字大牌。题字据《东京梦华录》卷六。'),
    'dragons':('龙首','门上龙首近景。龙角、须鬣和鳞纹为造型设计。'),
    'paper':('纸人','两竿之间的百戏人物。纸人所持乐器和服饰为造型设计。'),
    'fingers':('文殊','文殊跨狮。手指间的五道水随手掌转动。'),
    'lift':('辘轳','辘轳提水。悬桶和轴架的形制为机械推演。'),
    'reservoir':('桶口','翻桶入槽的机械推演。原书记有提水、贮水和放水三个动作。')
}
links=''.join(f'<a href="#scroll{i}">{e(t)}</a>' for i,t in enumerate(groups))
title=img(base/'public/stills/song.webp','汴京鳌山三维全景',1920)
body=[];md=['# '+name,'北宋　汴京　·　上元灯节']
prev=None
sources=q['sources']|q['supplements']
def locator(r):
    ref=sources[r['source']]['title']
    if r['source'] in ('07','09','11'):return ref
    return ref+'〈'+r['section']+'〉'
def label_of(c):
    names=[]
    for k in dict.fromkeys(r['source'] for r in c['evidence']):
        rows=[r for r in c['evidence'] if r['source']==k]
        if k=='07':n='柳永《迎新春》'
        else:n=locator(rows[0]) if len({r['section'] for r in rows})==1 else sources[k]['title']
        names.append(n.replace('孟元老',''))
    return '、'.join(names)
def text(p):
    return re.sub('“([^”]+)”',r'<span class="excerpt">“\1”</span>',e(p))
for i,n in enumerate(notes,1):
    g=n['group']
    if prev!=g:
        j=groups.index(g)
        label='其'+'一二三四'[j]
        md.append('## '+label+'　'+g)
        body.append(f'<h2 id="scroll{j}" data-no="{label}">{e(g)}</h2>')
        prev=g
    md+=[f"### {i:02d}　{n['title']}",*n['body']]
    paras=''.join(f'<p>{text(p)}</p>' for p in n['body'])
    evidence=[]
    refs={}
    for line in n['evidence']:
        source=sources[line['source']]
        cite=locator(line)
        refs[cite]=source['url']
        evidence.append(f'<blockquote>{e(line["text"])}<cite><a href="{e(source["url"])}" target="_blank" rel="noreferrer noopener">{e(cite)} ↗</a></cite></blockquote>')
    md.append('原书　'+'、'.join(f'[{key}]({url})' for key,url in refs.items()))
    body.append(f"""<section id="{n['id']}"><h3><b>{i:02d}</b>{e(n['title'])}</h3>{paras}
    <details><summary><span>{e(label_of(n))}</span></summary>{''.join(evidence)}</details></section>""")
    if n['id'] in plates:
        key,label=plates[n['id']]
        pic=img(d/'图版预览'/f'song-{key}.webp',label,704)
        body.append(f'<figure>{pic}<figcaption>三维推演　·　{e(label)}</figcaption></figure>')
md+=['---',q['credit']]
article=f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{name} · 上元灯录</title>
<style>{css}</style></head><body id="top">
<header>{title}<div><small>北宋　汴京　·　上元灯节</small><h1>{name}</h1></div></header>
<nav aria-label="篇目">{links}</nav><main>{''.join(body)}</main>
<footer><span>{e(q['credit'])}插图均取自汴京鳌山三维场景。</span><a href="#top">回卷首 ↑</a></footer></body></html>"""
doc=BeautifulSoup(article,'html.parser')
assert len(doc.select('section'))==18 and len(doc.select('img'))==8
assert len(doc.select('details'))==18 and [x.contents[0] for x in doc.select('blockquote')]==[r['text'] for n in notes for r in n['evidence']]
assert [p.get_text() for p in doc.select('p')]==[p for n in notes for p in n['body']]
assert doc.select('.excerpt') and all(s.get_text().strip() for s in doc.select('summary'))
(out/(name+'.md')).write_text('\n\n'.join(md)+'\n')
(d/(name+'.html')).write_text(article)
print(name,len(article.encode()),'bytes',len(doc.select('p')),'段',len(doc.select('blockquote')),'处节录')
