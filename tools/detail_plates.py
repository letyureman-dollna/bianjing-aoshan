"""从重新打开的场景取图。核对相机、帧号和工程摘要后，编成能返回三维机位的近观图集。"""
from concurrent.futures import ThreadPoolExecutor
from html import escape
from pathlib import Path
import json, subprocess, sys
from PIL import Image, ImageChops, ImageStat
from bs4 import BeautifulSoup
from catalog import ROOT,QA,CREST
from film_io import digest,send
FULL=ROOT/'delivery'
SECTIONS={'song':'汴京鳌山'}

materials=ROOT/'data/qa/craft'
cycles=materials/'song-final'
others=ROOT/'data/qa/icon-review/song-final'
gallery='鳌山近观'
sections={
    'roof':('檐口', '从筒瓦的断面，看到角梁下的一枚铜铎。'),
    'paper':('灯彩', '竹骨撑开绢纸，花枝、金线与珠串各在一层。'),
    'gate':('三门与彩棚','从凸起的金书望向门内，再往上看平棊里的莲花。'),
    'hoist':('山后辘轳','木桶升到轮下，短轴落入托座。沿着卷绳和轴耳看机械如何咬合。'),
    'dragon':('双龙','顺角须、鳞甲与灯盏，辨认两条草龙的不同姿态。'),
    'figure':('彩塑','文殊跨狮，普贤骑象。先看花冠与衣纹，再数指间飞泉。'),
    'paperart':('竿上百戏','两竿各悬八位纸人。风吹过后，纸衣与飘带各自转动。')}
def topic(q):
    name=q['id']
    if not q.get('scene'):return {1:'figure',2:'figure',3:'dragon',4:'paperart'}[q['index']]
    assert q['scene']=='song'
    if name in ('sg-top','sg-brooch','sg-crest','sg-balcony'):return 'roof'
    if q['index']==5:return 'hoist'
    if name in ('sg-inscription','sg-ceiling','sg-screen','sg-cranes','sg-corridor','sg-paint'):return 'gate'
    return 'paper'
def read(p):return json.loads(p.read_text())
def check_project(props,expected):
    if props['project']==expected:return
    # 单独调整相机后，只复用通过两版场景逐项比对、且全部拍摄参数相同的机位。
    record=read(QA/'camera-match.json')
    assert record['current']==expected and record['previous']==props['project']
    assert record['changed'].keys().isdisjoint(record['unchanged'])
    assert set(record['same'])=={'objects','meshes','lights','materials','groups','images','shapes','tracks','style'}
    lens=record['unchanged'][props['name']]
    for key in ('transform','lens','focus','fstop'):
        assert props[key]==lens[key],(props['name'],key)
def check_plate(src):
    # 全画面被失焦的前景挡住时，色差可能仍然很大。另在统一缩图上检查可辨的边缘。
    with Image.open(src) as im:
        assert im.size==(3840,2160) and im.mode=='RGB' and min(ImageStat.Stat(im).stddev)>4,src
        tile=im.convert('L').resize((960,540),Image.Resampling.LANCZOS)
    for x,y in ((1,0),(0,1)):
        delta=ImageChops.difference(tile.crop((0,0,960-x,540-y)),tile.crop((x,y,960,540)))
        if ImageStat.Stat(delta).mean[0]<.6:
            raise ValueError(f'{src.name} 缺少清晰边缘，检查镜头前方的遮挡或失焦。')
def replace(src,p):
    if p.is_file() and digest(p)==digest(src):return False
    send(src,p)
    return True

def preview(src,p,w,quality,changed=False):
    if changed or not p.exists() or p.stat().st_mtime_ns<src.stat().st_mtime_ns:
        p.parent.mkdir(exist_ok=True,parents=True)
        subprocess.run(['cwebp','-quiet',str(src),'-resize',str(w),str(w*9//16),'-m','5','-q',str(quality),'-o',str(p)],check=True)
    with Image.open(p) as im:
        assert im.size==(w,w*9//16)
        im.load()

def album():
    items=[]
    for section in ('craft','closeups'):
        for q in read(ROOT/f'art/cinema/{section}.json'):
            k=q['id'];scene=q.get('scene','song')
            title=q.get('side','')+(' · ' if q.get('side') else '')+q['title']
            items.append(dict(id=k,title=title,topic=topic(q),scene=scene,city=SECTIONS[scene],category=section,
                frame=q['frame'],caption=q['caption'],index=q['index'],num=len(items)+1,
                visit=f'../上元灯录.html?scene={scene}&view={q["index"]}&detail={k}'))
    assert len(items)==len(set(k['id'] for k in items))==52
    return items

def publish(home=FULL,partial=False,compact=False,draft=False):
    root=home/'附录'
    items=album()
    projects={} if compact or draft else {name:digest(FULL/(name+'.blend')) for name in SECTIONS}
    full=FULL/'附录'/gallery
    def mount(q):
        k=q['id'];scene=q['scene']
        fn=f'{q["num"]:02d}-{q["city"]}·{q["title"]}'
        q['file']=gallery+'/'+fn+('.webp' if compact else '.png')
        q['preview']=f'{gallery}/预览/{k}.webp'
        target=root/q['file']
        changed=False
        if compact:
            src=full/(fn+'.png')
            preview(src,target,1920,92)
        elif draft:
            src=QA/('song-check-wood' if q['category']=='craft' else 'song-check-icons')/(k+'.png')
            if not src.exists():return
            changed=replace(src,target)
        else:
            src=(cycles if q['category']=='craft' else others)/(k+'.png')
            info=src.with_suffix('.json')
            if partial and not info.exists():return
            s=read(info)
            props=s['settings']
            assert props['id']==k,k
            check_project(props,projects[scene])
            q['captureProject']=props['project']
            assert props['frame']==q['frame'] and props['samples']>=112 and props['name']=='细看 · '+q['title'],k
            assert s['digest']==digest(src),k
            check_plate(src)
            changed=replace(src,target)
        preview(src,root/q['preview'],896,89,changed)
        q.update(size=target.stat().st_size,sha256=digest(target))
        return q
    with ThreadPoolExecutor(3) as t:
        ready=[q for q in t.map(mount,items) if q]
    if partial:
        print('已放入图集',len(ready),'幅')
        return
    if not draft:
        assert len(ready)==len(items)==len(set(q['sha256'] for q in ready))
        if not compact:
            (QA/'detail-plates.json').write_text(json.dumps(dict(projects=projects,views=ready),ensure_ascii=False,indent=2))
    page=compose(ready,compact,draft)
    soup=BeautifulSoup(page,'html.parser')
    assert len(soup.select('a[data-key]'))==len(ready)
    for item in soup.select('[href],[src],[data-jump]'):
        for attr in ['href','src','data-jump']:
            if attr not in item.attrs:continue
            f=item[attr].split('?')[0].split('#')[0]
            if f and not (draft and f.startswith('../')):assert (root/f).is_file(),f
    (root/(gallery+'.html')).write_text(page)
    print('图集',len(ready),'幅',sum(q['size'] for q in ready),'字节')

def wide(partial=False):
    sha=digest(FULL/'song.blend')
    seen={}
    def save(name,src,frame,directory='stills'):
        target=FULL/directory/(('song-' if directory=='stills' else '')+name+'.png')
        previewfile=FULL/('附录/图版预览' if directory=='stills' else directory)/(('song-'+name if directory=='stills' else name+'-预览')+'.webp')
        if partial and not src.with_suffix('.json').is_file():return
        record=read(src.with_suffix('.json'))
        props=record.get('settings',record)
        check_project(props,sha)
        assert props['frame']==frame and props['samples']>=112,(name,props)
        if 'settings' in record:
            assert props['id']==src.stem,(name,props)
        else:assert props['camera']==name
        h=record.get('digest') or record['sha256']
        assert h==digest(src) and h not in seen.values()
        check_plate(src)
        seen[name]=h
        updated=replace(src,target)
        preview(src,previewfile,704,90,updated)
    for key in ('正观','御街','侧望','普贤','文殊','龙首','纸人'):
        save(key,others/(key+'.png'),1)
    save('门额',cycles/'sg-inscription.png',1)
    for key,frame in [('辘轳',42),('桶口',65)]:save(key,cycles/('song-'+key+'.png'),frame)
    for key,frame in [('拨叉',58),('木柜',85)]:save(key,QA/'song-hoist-final'/('song-'+key+'.png'),frame,'附录/机关对照')
    if not partial:
        assert len(seen)==12
        (QA/'wide.json').write_text(json.dumps(seen,ensure_ascii=False,indent=2))
    print('已同步',len(seen),'个机位')
def compose(items,compact=False,draft=False):
    css=(ROOT/'tools/detail_plates.css').read_text()
    js=(ROOT/'tools/detail_plates.js').read_text()
    kind='校样' if draft else '1,920 × 1,080' if compact else '3,840 × 2,160'
    selected=next(i for i in items if i['id']=='sg-brooch')
    option=['<button type="button" data-pick="all" aria-pressed="true">全卷</button>']
    groups=[]
    attr=lambda s:escape(s,quote=True)
    for k,(label,intro) in sections.items():
        sub=[it for it in items if it['topic']==k]
        if not sub:continue
        option.append(f'<button type="button" data-pick="{k}" aria-pressed="false">{label}</button>')
        rows=[]
        for q in sub:
            rows.append(f'''<a class="plate" href="{q['file']}" id="{q['id']}" data-key="{q['id']}" data-jump="{attr(q['visit'])}" data-copy="{attr(q['caption'])}" data-city="{q['city']}" data-f="{q['frame']}" aria-label="放大{q['title']}">
              <img src="{q['preview']}" alt="{q['title']}" width="896" height="504" loading="lazy"><span><b>{q['title']}</b><small>{q['city']}</small></span></a>''')
        groups.append(f'''<section data-topic="{k}"><div class="chapter"><h2>{label}</h2><p>{intro}</p><span>{len(sub)} 幅</span></div>
            <div class="grid">{''.join(rows)}</div></section>''')
    primary=attr(selected['visit'])
    feature='<a class="film" href="../汴京鳌山.mp4">观看短片　▷</a>' if (FULL/'汴京鳌山.mp4').is_file() and not draft else ''
    return f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>鳌山近观 · 上元灯录</title><style>{css}</style></head>
<body>
<header id="top"><a href="../上元灯录.html" class="brand">{CREST}上元灯录</a><div>{feature}<a href="../上元灯录.html">回到汴京　↗</a></div></header>
<main>
 <div class="front">
    <a href="{selected['file']}" id="hero" aria-label="放大滴水与莲纹瓦当"><img src="{selected['file']}" alt="灯盏与瓦当相间，金线勾出莲花轮廓。" width="3840" height="2160" fetchpriority="high"><span>＋</span></a>
    <div class="intro"><div class="meta">北宋汴京　／　上元灯录</div><h1>鳌山近观</h1>
      <p>从檐角的莲纹瓦当走到山后的辘轳。放大看灯笼上交错的丝线，也能转回同一处，亲手拨动机关。</p>
      <a class="primary" href="{primary}">转动镜头看瓦当　↗</a>
      <div class="spec">{len(items)} 幅　·　{kind}</div>
    </div>
 </div>
 <nav aria-label="图版题材">{''.join(option)}</nav>
 <div id="plates">{''.join(groups)}</div>
</main>
<footer><p>构件形制、纹样与灯色均为艺术推演。图版由 Blender Cycles 渲染，光线与互动版略有不同。</p><a href="#top">回卷首　↑</a></footer>
<dialog aria-labelledby="plateTitle" id="loupe">
  <div class="bar"><div><span class="counter"></span><span id="location"></span></div>
    <button id="close" aria-label="关闭图版">收起　×</button></div>
  <div id="glass" tabindex="0" role="region" aria-label="点击放大或还原，放大后可拖动查看"><img id="photo" alt="" draggable="false"></div>
  <div class="bottom"><div aria-live="polite"><h3 id="plateTitle"></h3><p id="explanation"></p></div>
    <div class="controls"><button id="prev" aria-label="上一幅">←</button><button id="zoom">原大</button><button id="next" aria-label="下一幅">→</button>
      <a id="visit">同机位观灯　↗</a><a id="file" download>保存　↓</a></div>
  </div>
</dialog>
<script>{js}</script></body></html>'''
if __name__=='__main__':
    draft='draft' in sys.argv
    if 'wide' in sys.argv or 'all' in sys.argv:wide('partial' in sys.argv)
    if 'wide' not in sys.argv or 'all' in sys.argv:
        publish(materials/'proof-gallery' if draft else FULL,partial='partial' in sys.argv,draft=draft)
