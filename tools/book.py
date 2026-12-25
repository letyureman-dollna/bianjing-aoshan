"""同一份经校读的 Markdown 排成可检索、可点击的图册和可离线阅读的长页。"""
from pathlib import Path
from urllib.parse import quote
from html import escape
from fontTools.ttLib import TTFont
from fontTools import subset
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuPen
from functools import lru_cache
from base64 import b64encode,b64decode
from collections import Counter
from io import BytesIO
import json,sys,re,subprocess as sp
import pymupdf as pdf

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'delivery'
QA=ROOT/'data/qa/validation'
QA.mkdir(parents=True,exist_ok=True)
FILE=ROOT/'content/research/上元灯山史料核查.md'
MD=FILE.read_text()
IS_TEST='--draft' in sys.argv
TARGET=QA/'book' if IS_TEST else OUT
TARGET.mkdir(parents=True,exist_ok=True)
ISBN='上元灯山史料核查'
W,H=618,880
margin=41
outer=W-2*margin
ink='202528'
red='983e24'
brown='715c46'
green='12585c'
blue='0d1824'
gold='edc585'
ivory='fbf3df'
paper='faf7ef'
def color(v):return tuple(int(v[i:i+2],16)/255 for i in (0,2,4))
def clean(t):return t.replace('*','')
def url(t):return quote(t,safe='/?%!:~@&=+.(),#-_')
def numbered(i):return f'{i:02d}'
def datauri(f):return 'data:image/jpeg;base64,'+b64encode(Path(f).read_bytes()).decode()
def article():
    sections=[]
    for i,x in enumerate(MD.split('\n## ')[1:],1):
        name,*lines=x.splitlines()
        k,title=name.split('｜',1)
        a=dict(id=i,tag=k,title=title,image=None,caption='',body=[],refs=[])
        for line in lines:
            line=line.strip()
            if not line:continue
            if line.startswith('!['):
                m=re.fullmatch(r'!\[([^\]]*)\]\((.+?)\)',line);assert m,line
                a['image']=Path(m[2]).stem
                a['caption']=m[1];continue
            if line.startswith('['):
                items=re.findall(r'\[([^\]]+)\]\((https://.+?)\)(?=[\s　]*\[|$)',line)
                assert len(items)==line.count('https:'),line
                a['refs'].extend([(label,url(v)) for label,v in items])
                continue
            if line.startswith('### '):a['body'].append(('h',line[4:]))
            elif line.startswith('> '):a['body'].append(('q',line[2:]))
            else:a['body'].append(('p',line))
        sections.append(a)
    return sections
sections=article()
assert len(sections)==10 and all(a["image"] for a in sections)
COVER="song-正观"
COVERT='上元灯录'
SUB='汴京鳌山 · 北宋的灯彩与水戏'
SERIES='史料核查与三维推演'
VERSE='望之蜿蜒如雙龍飛走。'
CREDIT='孟元老《东京梦华录》卷六　元宵'
GROUPS=[(1,2,'御街与三门'),(3,5,'两像与水路'),(6,8,'双龙、百戏与尺度'),(9,10,'木作与题名')]
EXTRA='图版目录点击题名进入专题史料核查与三维推演打开原文文献对读联网查阅书目从目录选读各章图录卷上元灯录御街夜观卷首查阅文献现有研究编校附记据孟元老上一章下一章竹木与灯纱制图三维推演图中光色依叙事安排。御街灯山资料时间阅读说明按原文核查可见动作可按图录返回前一页后一页查看大图收起附录灯节旧例年月日汴京宣和年间截图'
CORPUS=MD+EXTRA+COVERT+SUB+SERIES+VERSE+CREDIT+'图版目录文字索引文献图版点击题名回到目录联网打开所据版本。所有画面均为三维推演。'+''.join(x[2] for x in GROUPS)+''.join(chr(i) for i in range(32,127))+'　·◦×'
# 图册与同景近观共用字形。
EXHIBIT_TEXT=('tools/book.py','tools/read.js','tools/study.py','tools/study.js','tools/detail_plates.py','tools/detail_plates.js','art/cinema/craft.json','art/cinema/closeups.json',
              'art/cinema/panoramas.json','data/assets/studies.json','src/chapters.js','src/references.js')
for rel in EXHIBIT_TEXT:
    CORPUS+=''.join(sorted(set(re.findall(r'[\u3400-\u9fff\u3000-\u303f\uff01-\uff60]',(ROOT/rel).read_text()))))
def quadratic_font(face,name):
    """用连续的 TrueType 字形编号嵌入 CID 字体子集。"""
    em=face['head'].unitsPerEm
    fb=FontBuilder(em,isTTF=True)
    names=face.getGlyphOrder()
    fb.setupGlyphOrder(names)
    fb.setupCharacterMap(face.getBestCmap())
    glyphs=face.getGlyphSet()
    quadratic={}
    for key in names:
        pen=TTGlyphPen(None)
        glyphs[key].draw(Cu2QuPen(pen,max_err=em/1000,reverse_direction=True))
        quadratic[key]=pen.glyph()
    fb.setupGlyf(quadratic)
    fb.setupHorizontalMetrics({g:face['hmtx'][g] for g in names})
    hhea=face['hhea']
    fb.setupHorizontalHeader(ascent=hhea.ascent,descent=hhea.descent,lineGap=hhea.lineGap)
    metadata={'familyName':name,'styleName':'Regular','fullName':name+' Regular','psName':name+'-Regular','uniqueFontIdentifier':name+'-1','version':'Version 1.0'}
    for i,k in [(0,'copyright'),(13,'licenseDescription'),(14,'licenseInfoURL')]:
        value=face['name'].getDebugName(i)
        if value:metadata[k]=value
    fb.setupNameTable(metadata)
    os=face['OS/2']
    fb.setupOS2(sTypoAscender=os.sTypoAscender,sTypoDescender=os.sTypoDescender,sTypoLineGap=os.sTypoLineGap,usWinAscent=os.usWinAscent,usWinDescent=os.usWinDescent,fsType=0)
    fb.setupPost(keepGlyphNames=False)
    fb.setupMaxp()
    return fb.font
def stock_font(face,name):
    path=Path.home()/'Library/Fonts'/face
    if not path.exists() and (ROOT/'art/book'/f'{name}.ttf').exists():
        # 源码包附与正式版相同的已授权字体子集。
        f=TTFont(str(ROOT/'art/book'/f'{name}.ttf'))
        blob=BytesIO();f.save(blob)
        f.flavor='woff2';web=BytesIO();f.save(web)
        return blob.getvalue(),b64encode(web.getvalue()).decode()
    f=TTFont(str(path))
    cfg=subset.Options()
    cfg.name_IDs=[0,1,2,3,4,5,6,13,14];cfg.hinting=False;cfg.layout_features=['kern','locl']
    sb=subset.Subsetter(options=cfg);sb.populate(text=CORPUS);sb.subset(f)
    if 'CFF ' in f:f=quadratic_font(f,name)
    for r in f['name'].names:
        identity={1:name,3:name+'-1',4:name+' Regular',6:name+'-Regular',16:name,17:'Regular'}
        if r.nameID in identity:r.string=identity[r.nameID].encode(r.getEncoding())
    blob=BytesIO();f.save(blob)
    (ROOT/'art/book').mkdir(parents=True,exist_ok=True)
    (ROOT/'art/book'/f'{name}.ttf').write_bytes(blob.getvalue())
    f.flavor='woff2';web=BytesIO();f.save(web)
    return blob.getvalue(),b64encode(web.getvalue()).decode()
stock={n:stock_font(f,m) for n,m,f in [('Song','YuandengBook','SourceHanSerifCN-Medium.otf'),('Kai','YuandengBrush','LXGWWenKai-Regular.ttf')]}
fonts={k:pdf.Font(fontbuffer=x[0]) for k,x in stock.items()}
@lru_cache(None)
def width(t,s,k='Song'):return fonts[k].text_length(t,fontsize=s)
def settype(page,x,y,t,s,c=ink,k='Song',align=0):
    t=clean(t)
    if not t:return
    w=width(t,s,k)
    if align==-1:x-=w
    if align==1:x-=.5*w
    if x<-1 or x+w>W+1 or y-s<0 or y>H-1:raise ValueError((t,x,y,s,w,page.number))
    for ch in t:
        if not fonts[k].has_glyph(ord(ch)):raise ValueError(('无字形',ch,t))
    page.insert_text((x,y),t,fontsize=s,fontname=k,color=color(c))
    return pdf.Rect(x,y-s*1.01,x+w,y+s*.29)
def paperpage(pg,dark=False):
    for k in stock:pg.insert_font(fontname=k,fontbuffer=stock[k][0])
    pg.draw_rect(pg.rect,color=None,fill=color(blue if dark else paper))
def doclink(p,r,i):
    p.insert_link({'kind':pdf.LINK_GOTO,'page':i,'from':r,'to':pdf.Point(0,0),'zoom':0.})
def extlink(p,r,u):
    p.insert_link({'kind':pdf.LINK_URI,'from':r,'uri':u})
def bullet(pg,x,y,sz,hex):
    pg.draw_polyline([(x,y-sz),(x+sz,y),(x,y+sz),(x-sz,y),(x,y-sz)],width=0,color=None,fill=color(hex))
@lru_cache(None)
def pic(name):
    from PIL import Image
    src=OUT/'stills'/(name+'.png')
    if IS_TEST and not src.exists() and name=='song-门额':
        src=ROOT/'data/qa/craft/song-look/sg-inscription.png'
    f=QA/'print'/(name+'.jpg')
    f.parent.mkdir(parents=True,exist_ok=True)
    with Image.open(src) as image:
        assert image.width*9==image.height*16
        if not IS_TEST:assert image.size==(3840,2160)
        image.convert('RGB').resize((1760,990),Image.Resampling.LANCZOS).save(f,quality=94,optimize=True,subsampling=0)
    return f
def plate(pg,name,x,y,w):
    r=pdf.Rect(x,y,x+w,y+w*9/16)
    pg.insert_image(r,filename=str(pic(name)),keep_proportion=True)
    return r
def cover(p):
    paperpage(p,True)
    settype(p,W/2,72,'史  料  核  查  与  三  维  推  演',11.2,gold,align=1)
    settype(p,W/2,173,'上 元 灯 录',64.5,ivory,align=1)
    settype(p,W/2,224,SUB,17.4,'d9c7b0',align=1)
    plate(p,COVER,0,277,W)
    settype(p,W/2,699,VERSE,17.1,ivory,'Kai',align=1)
    settype(p,W/2,733,CREDIT,10.5,'b9b3a8',align=1)
    t='图 版 目 录'
    box=settype(p,W/2,821,t,12.5,gold,align=1)
    for x in [box.x0-12,box.x1+12]:bullet(p,x,816,2.6,gold)
    doclink(p,pdf.Rect(box.x0-26,box.y0-10,box.x1+26,box.y1+10),1)
def toc(p):
    paperpage(p)
    settype(p,margin,55,'上元灯录',11,red)
    settype(p,margin,106,'图版目录',30)
    settype(p,W-margin,103,'点击题名进入专题',10,brown,align=-1)
    w=(outer-25)/2
    for n,(start,end,label) in enumerate(GROUPS):
        x=margin+(n%2)*(w+25)
        y=137+(n//2)*342
        name=['song-御街','song-文殊','song-龙首','song-门额'][n]
        doclink(p,plate(p,name,x,y,w),start+1)
        y+=w*9/16+34
        settype(p,x,y,label,14.4,red)
        for i in range(start,end+1):
            y+=30
            a=sections[i-1]
            settype(p,x,y,numbered(i),10.6,brown)
            settype(p,x+29,y,a['title'],12.45,ink)
            doclink(p,pdf.Rect(x,y-16,x+w,y+7),i+1)
    settype(p,margin,836,'图中光色依叙事安排。所有画面均为三维推演。',9.9,brown)
def wrap(text,s,maximum,key='Song'):
    tokens=re.findall(r'[A-Za-z0-9]+(?:[_.:/,\-–][A-Za-z0-9]+)*|.',clean(text))
    enders='，。；！？、“”’）〉》】〕：·,.!?…％%'
    enders=enders.replace('“','')
    starts='（〈《【〔‘“'
    result=[];b=[];w=0
    for a in tokens:
        if not b and a.isspace():continue
        wa=width(a,s,key)
        if b and w+wa>maximum:
            move=[]
            while b and (b[-1][-1] in starts or (not move and a[:1] in enders)):
                move.insert(0,b.pop())
            if b:result.append(''.join(b).rstrip())
            b=move
            w=sum(width(u,s,key) for u in b)
            if not b and a.isspace():continue
        b.append(a);w+=wa
    if b:result.append(''.join(b).rstrip())
    if len(result)>=2 and len(result[-1])<4:
        prev=result[-2]
        i=len(prev)-5
        while i>0 and (prev[i] in enders or prev[i-1] in starts or prev[i].isascii() or prev[i-1].isascii()):i-=1
        if i>len(prev)*.56:
            result[-2]=prev[:i];result[-1]=prev[i:]+result[-1]
    for r in result:assert width(r,s,key)<maximum+.32,(r,maximum,width(r,s,key))
    return result
def layout_refs(a):
    rows=[];current=[];x=margin
    for label,uri in a['refs']:
        w=width(label,9.95)+10.
        if x+w>W-margin and current:
            rows.append(current);current=[];x=margin
        current.append((x,label,uri,w));x+=w+12.
    if current:rows.append(current)
    return rows
def refs(pg,a,rows):
    y=H-36-(len(rows)-1)*19
    for row in rows:
        for x,label,uri,w in row:
            bullet(pg,x+2.45,y-3.3,2.26,'ad703e')
            rect=settype(pg,x+9,y,label,9.95,green)
            extlink(pg,pdf.Rect(x,rect.y0-1,rect.x1+1,rect.y1+1),uri)
        y+=19
def typography(a,y,stop):
    # 每个专题在一页内完成，按段落算实际高度，保留文献链接净空。
    for scale in (1.033,1.015,1.,.985,.971,.963,.955,.94,.932,.922,.908,.9,.883,.866):
        start=y;lines=[];s0=scale*(1.085 if not a['image'] else 1.)
        for i,(style,text) in enumerate(a['body']):
            ty,fs,lead,col,ind,top={
                'h':('Song',14.42,23.1,red,0,11.31),
                'p':('Song',12.55,20.72,ink,0,5.7),
                'q':('Kai',14.5,21.8,'715138',18,3)
            }[style]
            fs*=s0;lead*=s0
            start+=top*s0 if i>0 and a['body'][i-1][0]!='h' else 0.
            rows=wrap(text,fs,outer-ind-(7 if ind else 0),ty)
            for j,r in enumerate(rows):
                lines.append([margin+ind,start+fs*.96,r,fs,col,ty,style,j])
                start+=lead
            if style=='q':start+=3.02
        if start<=stop+.75:return (lines,s0,start)
    raise RuntimeError((a['title'],stop,start))
def topic(p,a):
    paperpage(p)
    settype(p,margin,38,numbered(a['id']),11.3,red)
    bullet(p,margin+29.35,33.7,2.32,red)
    settype(p,margin+42,38,a['tag'],11.1,red)
    settype(p,margin,82,a['title'],26.6,ink)
    goto=settype(p,W-margin,38,'图版目录',10.5,brown,align=-1)
    for dx in (-13.,-8.6):
        for dy in (-7.6,-3.2):
            p.draw_rect(pdf.Rect(goto.x0+dx,38+dy,goto.x0+dx+2.89,38+dy+2.89),fill=color(brown),color=None)
    doclink(p,pdf.Rect(goto.x0-22,goto.y0-4,goto.x1+3,goto.y1+4),1)
    y=112.
    if a['image']:
        rect=plate(p,a['image'],margin,y,outer)
        y=rect.y1+18.9
        for row in wrap(a['caption'],10.08,outer):
            settype(p,margin,y,row,10.08,brown)
            y+=14.2
        y+=11.
    entries=layout_refs(a)
    stop=H-31-19*len(entries)-(13 if entries else 0)
    lines,scale,last=typography(a,y,stop)
    if a['image']:
        # 低密度段落利用空白增大各节间距，便于读纸本。
        extra=min(6.8,max(0,(stop-last-1)/(1+sum(x[6]=='h' for x in lines))))
    else:extra=0.
    sumEx=0.
    for x,y,t,fs,co,k,ty,j in lines:
        if ty=='h' and j==0:sumEx+=extra
        y+=sumEx
        if ty=='q' and not j:
            bullet(p,x-12.7,y-5.6,3.87,'b98249')
        r=settype(p,x,y,t,fs,co,k)
        assert r.y1+1.2<stop+3,(a['title'],r,stop)
    if entries:refs(p,a,entries)
    return dict(title=a['title'],id=a['id'],refs=len(a['refs']),fontSize=round(scale*12.55,3),gap=round(stop-r.y1,2),image=a['image'])
def makepdf():
    doc=pdf.open()
    for i in range(len(sections)+2):doc.new_page(width=W,height=H)
    cover(doc[0]);toc(doc[1])
    tr=[[1,'图版目录',2]];report=[]
    for i,a in enumerate(sections):
        tr.append([1,numbered(i+1)+'　'+a['title'],i+3])
        report.append(topic(doc[i+2],a))
    doc.set_toc(tr,collapse=1)
    doc.set_metadata({'title':COVERT+' · '+SERIES,'subject':SUB,'keywords':'上元 北宋 汴京 鳌山 灯彩 水戏 三维机关','author':COVERT,'creator':'上元灯录 · 图录'})
    dest=TARGET/(ISBN+'.pdf')
    doc.save(dest,garbage=4,deflate=True,deflate_images=True,deflate_fonts=True,use_objstms=1)
    doc.close()
    test=pdf.open(dest)
    assert len(test)==len(sections)+2
    links=[l for p in test for l in p.get_links()]
    uris=[l['uri'] for l in links if l['kind']==pdf.LINK_URI]
    expected=[r[1] for a in sections for r in a['refs']]
    assert Counter(uris)==Counter(expected),(Counter(uris)-Counter(expected),Counter(expected)-Counter(uris))
    for i,a in enumerate(sections,2):
        pg=test[i];txt=pg.get_text()
        def squash(v):return re.sub(r'\s','',clean(v))
        if squash(a['title']) not in squash(txt):raise AssertionError([a['title'],txt[:100]])
        for k,t in a['body']:
            if squash(t) not in squash(txt):
                raise AssertionError([a['title'],squash(t),squash(txt)])
        assert '\ufffd' not in txt
        for xx in pg.get_links():assert pg.rect.contains(xx['from'])
    go=[l['page'] for l in links if l['kind']==pdf.LINK_GOTO]
    assert len(go)==2*len(sections)+1+len(GROUPS) and all(1<=g<len(test) for g in go)
    stats={'pages':len(test),'topics':len(report),'urls':len(uris),'uniqueUrls':len(set(uris)),'internal':len(go),'topicsChecked':report}
    (QA/('book-draft.json' if IS_TEST else 'book.json')).write_text(json.dumps(stats,ensure_ascii=False,indent=2))
    print(dest.name,len(test),len(uris),len(set(uris)),min(x['fontSize'] for x in report),round(dest.stat().st_size/1e6,2),'MB')
    d=QA/'book'
    d.mkdir(exist_ok=True)
    for pg in test:
        pixels=pg.get_pixmap(matrix=pdf.Matrix(1.17,1.17),alpha=False)
        pixels.save(d/('%02d.png'%(pg.number+1)))
        if pg.number==0:
            assert max(pg.get_pixmap(clip=pdf.Rect(99,108,527,181),colorspace=pdf.csGRAY).samples)>180
        else:
            # 提取文本成功也可能缺字。逐行抽取正文图像检查前景笔画。
            for b in pg.get_text('dict',flags=pdf.TEXTFLAGS_DICT & ~pdf.TEXT_PRESERVE_IMAGES)['blocks']:
                for line in b.get('lines',[]):
                    for run in line['spans']:
                        if not re.search(r'[\u3400-\u9fff]',run['text']):continue
                        r=pdf.Rect(run['bbox'])
                        assert min(pg.get_pixmap(clip=r,colorspace=pdf.csGRAY).samples)<176,(pg.number,run['text'])


def inline(t):
    t=re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',escape(t))
    return re.sub(r'\*([^*]+?)\*',r'<em>\1</em>',t)
def htmlpic(name,caption,load='lazy'):
    return f'<button class="enlarge" aria-label="查看大图　{escape(caption)}"><img src="{datauri(pic(name))}" width="1760" height="990" loading="{load}" decoding="async" alt="{escape(caption)}"></button>'
def makehtml():
    css=(ROOT/'tools/read.css').read_text()
    for family in ['Song','Kai']:
        css='@font-face{font-family:'+family+';src:url("data:font/woff2;base64,'+stock[family][1]+'") format("woff2");font-display:swap}\n'+css
    licenses='\n\n'.join(p.read_text() for p in sorted((OUT/'licenses').glob('*OFL.txt')))
    script=(ROOT/'tools/read.js').read_text().replace('/*LOOKUP*/{}',(ROOT/'content/research/检索异体字.json').read_text().strip())
    rows=[f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{COVERT} · {SERIES}</title><style>{css}</style></head>
<body><a class="skip" href="#index">转到目录</a>
<header id="top">
   <div class="front"><span>{SERIES}</span><h1>{COVERT}</h1><p>{SUB}</p></div>
   <div class="lamp">{htmlpic(COVER,"汴京灯山正面。场景依文献推演。","eager")}</div>
   <div class="opening"><blockquote>{VERSE}</blockquote><small>{CREDIT}</small>
   <a class="seal" href="#index">图版目录</a></div>
</header>
<div class="spine"><a href="#top">上元灯录</a><span id="current">史料核查</span>
<div><button id="night" aria-pressed="false">夜读</button><a href="#index">目录</a></div></div>
<nav id="index" aria-label="图版目录"><div class="mast"><h2>图版目录</h2><div><label for="search">检索正文</label><input type="search" id="search" placeholder="辘轳、绞水、双龙……" autocomplete="off"></div></div>
<div class="prompt"><span id="found" aria-live="polite">{len(sections)} 个专题</span>　单击图版可放大，文献链接需联网。</div>
<div class="contents">''']
    for start,stop,g in GROUPS:
        rows.append(f'<section><h3>{g}</h3>')
        for j in range(start,stop+1):
            a=sections[j-1]
            rows.append(f'<a class="toc" href="#t{j}"><span>{numbered(j)}</span>{escape(a["title"])}</a>')
        rows.append('</section>')
    rows.append('</div></nav><main>')
    for a in sections:
        i=a['id']
        rows.append(f'<article id="t{i}"><div class="kicker">{numbered(i)}　◇　{escape(a["tag"])}</div><h2>{escape(a["title"])}</h2>')
        if a['image']:
            rows.append('<figure>'+htmlpic(a['image'],a['caption'])+'<figcaption>'+escape(a['caption'])+'</figcaption></figure>')
        rows.append('<div class="read">')
        for ty,t in a['body']:
            tag={'h':'h3','p':'p','q':'blockquote'}[ty]
            rows.append(f'<{tag}>{inline(t)}</{tag}>')
        rows.append('</div>')
        if a['refs']:
            rows.append('<aside><h4>查阅文献</h4>')
            for label,uri in a['refs']:
                rows.append(f'<a href="{escape(uri)}" target="_blank" rel="noopener noreferrer">{escape(label)}</a>')
            rows.append('</aside>')
        prev=f'<a href="#t{i-1}">← 上一章</a>' if i>1 else '<a href="#top">卷首</a>'
        nxt=f'<a href="#t{i+1}">下一章 →</a>' if i<len(sections) else '<a href="#top">卷首</a>'
        rows.append('<div class="flip">'+prev+'<a href="#index">目录</a>'+nxt+'</div></article>')
    rows.append(f'''</main><footer><h2>{COVERT}</h2><p>全册图版均为三维推演。</p><details><summary>字体与授权</summary>
<pre lang="en">{escape(licenses)}</pre></details></footer>
<dialog id="plate" aria-label="大图"><div class="wrap"><img id="large" alt=""></div>
<div class="tools"><button id="prev" aria-label="前一幅">←</button><span id="legend"></span><button id="next" aria-label="后一幅">→</button>
<button id="zoom">原大</button><button id="done">收起</button></div></dialog>
<script>{script}</script></body></html>''')
    dest=TARGET/(ISBN+'.html')
    dest.write_text('\n'.join(rows))
    from bs4 import BeautifulSoup
    import base64
    from PIL import Image
    page=BeautifulSoup(dest.read_text(),'html.parser')
    ids=[el['id'] for el in page.select('[id]')]
    assert len(ids)==len(set(ids))
    urls=[a['href'] for a in page.select('a[href^="https:"]')]
    assert Counter(urls)==Counter(uri for s in sections for _,uri in s['refs'])
    for el in page.select('a[href^="#"]'):assert el['href'][1:] in ids
    assert len(page.select('article'))==len(sections)==len(page.select('.toc'))
    for i,a in enumerate(sections,1):
        art=page.select_one('#t'+str(i))
        assert art.h2.text==a['title']
        assert [e.text for e in art.select('.read > *')]==[clean(t) for _,t in a['body']]
        if a['image']:assert art.figcaption.text==a['caption']
    for asset in page.select('img[src]'):
        assert asset['src'].startswith('data:image/jpeg;base64,')
        with Image.open(BytesIO(base64.b64decode(asset['src'].split(',')[1],validate=True))) as im:
            assert im.size[0]/im.size[1]==16/9
            im.load()
    sp.run(['node','--check',str(ROOT/'tools/read.js')],check=True)
    stats={'topics':len(sections),'refs':len(urls),'anchors':len(page.select('a[href^="#"]')),'images':len(page.select('img[src]')),'bytes':dest.stat().st_size}
    (QA/('read-draft.json' if IS_TEST else 'read.json')).write_text(json.dumps(stats,ensure_ascii=False,indent=2))
    print(dest.name,stats)
if __name__=='__main__':
    makepdf()
    makehtml()
    (TARGET/'附录').mkdir(exist_ok=True)
    (TARGET/'附录/yuandeng.woff2').write_bytes(b64decode(stock['Song'][1]))

