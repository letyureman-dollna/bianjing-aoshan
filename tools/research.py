"""校核汴京鳌山手记，在同一来源上生成可阅读和可筛选的文本。"""
import sys, json, csv, io, re
from collections import Counter
from hashlib import sha256
from catalog import ROOT, RESEARCH, QA, DATA, BOOKS, SOURCES, CHAPTERS, canonical, normalized, fingerprint

record=RESEARCH/'汴京鳌山考据.json'
book=RESEARCH/'汴京鳌山考据.md'
table=RESEARCH/'汴京鳌山引文.tsv'
check=QA/'notes-check.json'
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
sha=lambda p:sha256(p.read_bytes()).hexdigest()
d=read(record)
notes,sources=d['notes'],d['sources']
chron=d['chronicle']
names={n['id']:n['title'] for n in chron}
full_sources={**sources,**d['supplements']}
extra_table=RESEARCH/'上元纪事引文.tsv'
# 对照每一处正文引号，表中只列本篇引语实际用到的繁简字形。
variants=str.maketrans('遊兩廊預賞錦繡輝門樂鵓鴿兒開舊達縱觀燈宮嬪聲聞於數萬盞雙龍飛風動搖轆轤絞處櫃貯時瀑狀樓燭滅樹銀橋鐵鎖戲觀遊兒遠畢爭僕顧悵豈華夢覺還鄉啟則間綵與衛紅袍獨羅張劍來錄','游两廊预赏锦绣辉门乐鹁鸽儿开旧达纵观灯宫嫔声闻于数万盏双龙飞风动摇辘轳绞处柜贮时瀑状楼烛灭树银桥铁锁戏观游儿远毕争仆顾怅岂华梦觉还乡启则间彩与卫红袍独罗张剑来录')
views=CHAPTERS['song']['views']
details={item['id']:item for p in ['craft','closeups'] for item in read(ROOT/'art/cinema'/(p+'.json'))}
lookup={n['id']:n for n in notes}
def single(key):
    q=DATA/(key+'.json')
    snap=read(q)
    pieces=[snap.get('body',''),*snap.get('fragments',[]),snap.get('intro','')]
    return canonical(snap['url']),[normalized(v) for v in pieces],sha(q)

def validate():
    assert d['title']=='汴京鳌山' and len(lookup)==len(notes)==18
    assert set(s['key'] for s in sources.values())==set(SOURCES)
    assert len(sources)==len(BOOKS)==8
    assert set(BOOKS)=={canonical(s['url']) for s in sources.values()}
    assert set(sources)=={q['source'] for n in notes for q in n['evidence']}
    for k,s in sources.items():
        assert BOOKS[canonical(s['url'])]['id']==int(k)
        assert s['url'].startswith('https://')
    assert len(set(n['group'] for n in notes))==4
    for n in notes:
        assert n['topic'] and n['chapter'] in names and 'story' not in n
        assert re.fullmatch('[a-z-]+',n['id'])
        assert n['kind'] in ('载述','对读','推演','待考') and n['reading'] and n['boundary'] and n['action']
        assert 0<=n['view']<len(views) and n['evidence']
        if 'detail' in n:
            assert details[n['detail']]['index']==n['view']
        for e in n['evidence']:assert e['section'] and e['text'] and e['source'] in sources
    assert len(names)==len(chron)==18 and len(set(c['group'] for c in chron))==4
    assert {k:v['key'] for k,v in d['supplements'].items()}=={'09':'dongjing-preface','10':'dongjing2-street','11':'suweidao-shiwu'}
    assert all(s['url'].startswith('https://') for s in full_sources.values())
    assert set(d['supplements'])<={e['source'] for c in chron for e in c['evidence']}
    assert Counter(x for c in chron for x in c['studies'])==Counter(lookup.keys())
    for c in chron:
        assert re.fullmatch('[a-z-]+',c['id']) and c['spot'] and c['action']
        assert all(lookup[x]['chapter']==c['id'] for x in c['studies'])
        assert 0<=c['view']<len(views) and c['evidence'] and len(c['body'])>=3
        assert all(e['source'] in full_sources and e['text'] and e['section'] for e in c['evidence'])
        if 'detail' in c:assert details[c['detail']]['index']==c['view']
        plain=''.join(c['body'])
        assert plain.count('“')==plain.count('”')
        for phrase in re.findall('“([^”]+)”',plain):
            assert any(normalized(phrase) in normalized(e['text'].translate(variants)) for e in c['evidence']),(c['id'],phrase)
    for tag in ['winter','gates','colour']:
        assert 'data-note="'+tag+'"' in (ROOT/'index.html').read_text()
    assert '东京梦华录' in (ROOT/'index.html').read_text()
    for key in ['src/entry.js','src/water-journey.js','tools/model-kit.mjs']:
        assert all(q in lookup for q in re.findall(r"note:\s*'([a-z-]+)'",(ROOT/key).read_text()))

def rows_and_reading():
    tsv=io.StringIO()
    wr=csv.writer(tsv,delimiter='\t',lineterminator='\n')
    wr.writerow(['条目','分卷','纪事篇名','考据题名','判断','出处编号','电子本','定位','原文节录','释读','复原说明','机位编号','机位名','近景','手记参数','现场参数','出处链接'])
    intro="""# 汴京鳌山｜原文与构件

宣德楼对面，草把扎成的两条龙远看如飞，纸糊的百戏人物随风而起。再往下，文殊、普贤的手会动，指间各有五道水。孟元老接着写了辘轳和木柜，汴京上元的一场水戏由此留下了提水、蓄水和放水的次序。

《汴京上元纪事》沿着节令讲述从立木到收灯的经过。本册按山棚、灯彩、提水与放水分列 18 则考据，可从构件回查原句，也可从原句找到三维机位。

## 灯期与地点

- **冬至以后**　开封府在大内前立木扎棚，正对宣德楼。御街两廊已有游人。宣和年间腊月的“预赏”另见景龙门一带。
- **正月初七**　孟元老记使臣辞朝，灯山上彩。面北横列三门，上悬“宣和与民同乐”大牌。
- **正月十四至十六**　十四日晚御辇倒行观灯，十五日车驾赴上清宫，十六日车驾不出。卷六分日记事，三日所见各有不同。
- **十六夜三鼓**　宣德楼放下红纱小灯球，随后击鞭，宫前山楼熄灯。相国寺和坊巷灯火仍盛。节末另有“收灯都人出城探春”一节。

## 从记载到画面

“载述”标出文献明确提到的细节。“对读”并列不同文本。“推演”说明为演示补出的构件。“待考”保留尚无定论的问题。

技术条目共列 31 处节录，涉及 8 个电子页面，含同书异本和现代文章。《汴京上元纪事》另备《上元纪事引文》表，补入孟元老自序、卷二〈御街〉和苏味道的诗。各表保留所据录本原字。电子本的标点、分段和异文须结合具体版本阅读。

将文末参数接在《上元灯录》的网址后即可直达相应页面。用 `?view=9` 细看翻桶拨叉，用 `?note=fork&source=1` 查阅它所关联的提水记载。"""
    md=[intro]
    rows=[]
    group=None
    for i,n in enumerate(notes,1):
        if n['group']!=group:
            group=n['group'];md.append('## '+group)
        md.append(f"### {i:02d}　{n['topic']}　〔{n['kind']}〕")
        md.append(n['reading'])
        key=n['id'];view=n['view'];title=views[view]['title'];detail=n.get('detail','')
        camera=f'?view={view}'+('&detail='+detail if detail else '')
        leaf='?note='+key+'&source=1'
        for e in n['evidence']:
            num=e['source'];s=sources[num]
            md.append('> '+e['text']+'\n>\n> —— ['+num+'　'+s['title']+' · '+e['section']+']('+s['url']+')')
            row=[key,group,names[n['chapter']],n['topic'],n['kind'],num,s['title'],e['section'],e['text'],n['reading'],n['boundary'],view,title,detail,leaf,camera,s['url']]
            wr.writerow(row)
            rows.append(dict(note=key,source=num,section=e['section'],quote=e['text']))
        md.append('**复原说明**　'+n['boundary'])
        md.append('注释　`'+leaf+'`　　'+n['action']+'　`'+camera+'`')
    md.append('## 书目与定位')
    for num,s in sources.items():
        b=BOOKS[canonical(s['url'])]
        md.append(f"**{num}**　[{s['title']}]({s['url']})　{b['locator']}。{b['note']}")
    md.append('## 订正与引用')
    md.append('引用古籍请同时保留书名、卷次和所据版本。引用本作释读或图像时请保留“汴京鳌山 · 三维推演”及取得版本。提交异文时请附条目标识、拟改字句、书名卷次和能定位的影印页或链接。电子点校、现代文章、图像和原创解说的权利分别核对。')
    return rows,tsv.getvalue(),'\n\n'.join(md)+'\n'

def historical_rows():
    t=io.StringIO()
    w=csv.writer(t,delimiter='\t',lineterminator='\n')
    w.writerow(['节次','篇目','节名','原书','篇章','节录','在线底本','纪事定位','关联考据'])
    records=[]
    for i,c in enumerate(chron,1):
        for q in c['evidence']:
            k=q['source']
            source=full_sources[k]
            w.writerow([i,c['group'],c['title'],source['title'],q['section'],q['text'],source['url'],'?note='+c['id'],','.join(c['studies'])])
            records.append(dict(note=c['id'],source=k,section=q['section'],quote=q['text']))
    return records,t.getvalue()

def main():
    validate()
    rows,tab,md=rows_and_reading()
    narrative,citations=historical_rows()
    assert len(rows)==31 and len(narrative)==50
    quotes=sum(''.join(c['body']).count('“') for c in chron)
    verify='--verify' in sys.argv or not DATA.is_dir()
    assert quotes==31
    counts=dict(notes=len(notes),groups=4,sources=len(sources),citations=len(rows),distinct=len(set((r['source'],r['quote']) for r in rows)),labels=dict(Counter(n['kind'] for n in notes)))
    counts.update(chronicle=len(chron),chronicleCitations=len(narrative),inlineQuotes=quotes,
        chronicleSources=len(set(r['source'] for r in narrative)),allSources=len(full_sources))
    rows=rows+narrative
    record_hash=fingerprint(d)
    if verify:
        report=read(check)
        assert report['counts']==counts and report['input']==record_hash
        assert report['rows']==rows and set(report['sourceSHA256'])==set(full_sources)
        assert report['review']==fingerprint([record_hash,rows,report['sourceSHA256']])
        assert tab==table.read_text() and md==book.read_text() and citations==extra_table.read_text()
        print('复核手记、输出和既有记录，未读取外部原文。',counts)
        return
    texts={num:single(s['key']) for num,s in full_sources.items()}
    for row in rows:
        source=row['source']
        url,parts,_=texts[source]
        assert url==canonical(full_sources[source]['url'])
        assert any(normalized(row['quote']) in segment for segment in parts),row
    hashes={num:v[2] for num,v in texts.items()}
    result=dict(method='各条引文分别匹配本地所存同一段录文，忽略标点和空白。没有拼接片段、简繁替换或版本裁定。',counts=counts,
        input=record_hash,sourceSHA256=hashes,rows=rows,review=fingerprint([record_hash,rows,hashes]))
    check.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    table.write_text(tab);book.write_text(md);extra_table.write_text(citations)
    print('逐条匹配本地留存的电子文本。',counts)
if __name__=='__main__':main()
