"""逐条核查汴京鳌山展签、研究册与本地留存的引文。"""
from pathlib import Path
from hashlib import sha256
from urllib.parse import unquote,quote
from html import escape as esc
import subprocess as sp
import re,csv,json,unicodedata as ud

ROOT=Path(__file__).resolve().parents[1]
RESEARCH=ROOT/'content/research'
DATA=ROOT/'data/sources'
QA=ROOT/'data/qa/validation'
DEST=ROOT/'delivery/附录'
CIT=QA/'citations.json'
for folder in (DEST,QA):folder.mkdir(exist_ok=True,parents=True)
def node_info():
    program="""import {chapters} from './src/chapters.js'
import {references} from './src/references.js'
import {crest} from './src/icons.js'
import {route,tourDuration} from './src/tour.js'
console.log(JSON.stringify({chapters,references,crest,route,tourDuration}))"""
    return json.loads(sp.check_output(['node','--input-type=module','-e',program],cwd=ROOT))
DATASET=node_info()
CHAPTERS=DATASET['chapters']
REFS=DATASET['references']
CREST=DATASET['crest']
MD=(RESEARCH/'上元灯山史料核查.md').read_text()
TABLE=(RESEARCH/'书目定位.tsv').read_text()
LOOKUP=json.loads((RESEARCH/'检索异体字.json').read_text())
def canonical(u):
    return unquote(u.split('#')[0]).strip()
def encoded(u):
    return quote(u,safe='/?%!:~@&=+.(),#-_')
def digest(s):
    return sha256(s.encode()).hexdigest()
def normalized(s):
    # 只忽略版面空白、标点和大小写。繁简字与异体字仍逐字核查。
    return ''.join(c for c in s.casefold() if not c.isspace() and ud.category(c)[0] not in ('Z','P','C'))
def attr(x):return esc(str(x),quote=True)
def get_sections():
    topics=[]
    for i,part in enumerate(MD.split('\n## ')[1:],1):
        lines=part.splitlines()
        era,title=lines[0].split('｜',1)
        item=dict(id=i,title=title,era=era,refs=[],quotes=[])
        for ln in (s.strip() for s in lines[1:]):
            if ln.startswith('['):
                pairs=re.findall(r'\[([^\]]+)\]\((https://.+?)\)(?=[\s　]*\[|$)',ln)
                assert len(pairs)==ln.count('https://'),ln
                item['refs'].extend(pairs)
            if ln.startswith('> '):item['quotes'].append(ln[2:])
        topics.append(item)
    return topics
TOPICS=get_sections()
def books():
    rows=list(csv.reader(TABLE.splitlines(),delimiter='\t'))[1:]
    # 同一书页可以在多个专题出现。始终按书目中的链接认领编号，避免增补引文后串号。
    links={}
    for i,(num,period,kind,title,locator,note,url) in enumerate(rows,1):
        u=canonical(url)
        assert int(num)==i and u not in links and u.startswith('https://'),(num,title,u)
        links[u]=dict(id=i,period=period,kind=kind,title=title,locator=locator,note=note,url=encoded(url),topics=[],labels=[],entries=[])
    for a in TOPICS:
        for label,url in a['refs']:
            u=canonical(url)
            assert u in links,(a['title'],url)
            assert a['id'] not in links[u]['topics'],(a['title'],url)
            links[u]['topics'].append(a['id'])
            links[u]['labels'].append(label)
    assert len(rows)==len(links)==8
    assert all(b['topics'] for b in links.values()),[b['title'] for b in links.values() if not b['topics']]
    return links
BOOKS=books()
SOURCES={
    'dongjing6':('上燈山尖高處','如雙龍飛走','風動宛若飛仙','宣和與民同樂'),
    'extract-shidianDJ':('绞水','宣和与民同乐','都门道','各于手指出水五道'),
    'extract-song113':('皇城雉堞','張樂陳燈'),
    'xuane':('長一十六丈','闊二百六十五步','宣和綵山','鼇山'),
    'yulan196':('銅龍吐水','銅仙人銜杯'),
    'extract-paperFull':('宣和五年','高一十六丈','三百六十五步'),
    'extract-yue':('十里燃绛树','鳌山耸','喧喧箫鼓'),
    'extract-liu2':('十里然绛树','鳌山耸','喧天箫鼓'),
}
def fingerprint(obj):
    return digest(json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(',',':')))
def evidence_inputs():
    return dict(research=digest(MD),table=digest(TABLE),lookup=fingerprint(LOOKUP),
                labels=fingerprint(CHAPTERS['song']['entries']),links=fingerprint(REFS))
def verify_record():
    # 可分发的工程不带著作全文。在这一模式下，既不重写证据，也不声称已回查原文。
    report=json.loads(CIT.read_text())
    assert report['inputs']==evidence_inputs(),'史料、书目或展签已改变，须重新回查原文'
    record=report['sources']
    assert report['sha256']==fingerprint(record)
    assert set(record)==set(SOURCES)
    actual=[];labels=[]
    for key,part in record.items():
        url=part['url']
        book=BOOKS[url]
        assert part['source']==book['title'] and part['topics']==book['topics']
        assert part['matched']==list(SOURCES[key]) and re.fullmatch('[0-9a-f]{64}',part['digest'])
        for item in part['chapters']:
            assert item['id'] in book['topics']
            actual.append((item['id'],item['quote']))
        for item in part['labels']:
            assert canonical(REFS[key])==url
            labels.append((key,item['title'],item['quote']))
    assert sorted(actual)==sorted((t['id'],q) for t in TOPICS for q in t['quotes'])
    assert sorted(labels)==sorted((k,t,q) for _,t,q,_,_,k in CHAPTERS['song']['entries'])
    assert report['counts']==dict(topics=len(TOPICS),sources=len(BOOKS),links=sum(len(a['refs']) for a in TOPICS),
                                  quotedLabels=len(labels),bookQuotes=len(actual),terms=sum(map(len,SOURCES.values())))
    print('仅核对留存记录，未复查原文。',report['counts'])
def verify():
    assert list(CHAPTERS)==['song'] and len(TOPICS)==10
    assert all(s['scene']=='song' for s in DATASET['route'])
    if not DATA.is_dir():return verify_record()
    record={};targets={}
    for key,terms in SOURCES.items():
        path=DATA/(key+'.json')
        d=json.loads(path.read_text())
        u=canonical(d['url'])
        book=BOOKS[u]
        content=normalized(d.get('body','')+'\n'+'\n'.join(d.get('fragments',[]))+'\n'+d.get('intro',''))
        for phrase in terms:assert normalized(phrase) in content,(key,phrase)
        targets[u]=(key,content)
        record[key]=dict(source=book['title'],url=u,digest=sha256(path.read_bytes()).hexdigest(),
                         matched=terms,topics=book['topics'],chapters=[],labels=[])
    for topic in TOPICS:
        for quote_text in topic['quotes']:
            matches=[k for _,url in topic['refs'] for k,s in [targets[canonical(url)]] if normalized(quote_text) in s]
            assert matches,(topic['title'],quote_text)
            record[matches[0]]['chapters'].append(dict(id=topic['id'],quote=quote_text))
    for level,title,q,text,label,key in CHAPTERS['song']['entries']:
        k,source=targets[canonical(REFS[key])]
        assert k==key and normalized(q) in source,(k,title,q)
        record[key]['labels'].append(dict(title=title,quote=q))
    labels=sum(len(x['labels']) for x in record.values())
    quotes=sum(len(x['chapters']) for x in record.values())
    assert quotes==labels==8 and set(targets)==set(BOOKS)
    report=dict(method='引文与留存电子本逐字核对，略去标点和空格。书目链接与留存来源比对。未校定底本，未检验网站长期可用性。',
                counts=dict(topics=len(TOPICS),sources=len(BOOKS),links=sum(len(a['refs']) for a in TOPICS),
                quotedLabels=labels,bookQuotes=quotes,terms=sum(map(len,SOURCES.values()))),sources=record,inputs=evidence_inputs(),sha256=fingerprint(record))
    CIT.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print(report['counts'])
if __name__=='__main__':verify()
