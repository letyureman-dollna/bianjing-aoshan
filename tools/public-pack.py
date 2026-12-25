"""分装本地阅览、模型、网页资源和 GitHub 候选包。无外发、建仓或改许可操作。"""
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory
from hashlib import sha256
import os, sys, unicodedata, json, zipfile, subprocess, re, csv
from urllib.parse import unquote
from markdown_it import MarkdownIt
from bs4 import BeautifulSoup
from package import ROOT, QA, TEMP, digest, content_check

D=ROOT/'delivery'
samples=ROOT/'content/guide/发行样板'
runtime=ROOT/'data/assets/runtime.json'
payload=['考据资料','模型','网页资源','GitHub候选']
file='汴京鳌山-'
qa='data/qa/validation/'
how='content/guide/'
chapters=['content/story/汴京上元纪事.md','delivery/附录/汴京上元纪事.html','delivery/附录/汴京鳌山考据.html']
reports=[qa+k+'.json' for k in ('citations','notes-check')]
support=[qa+'exchange/'+k+'.json' for k in ('Aoshan-Hoist-report','Aoshan-White-report','blend-proof','projections/scale')]
links=MarkdownIt('commonmark').enable('table')
def text(p):return p.read_text(encoding='utf-8')
def read(p):return json.loads(text(p))
def template(k):return text(samples/(k+'.md'))
def checksafe(name):
    p=PurePosixPath(name)
    assert str(p)==name and not p.is_absolute() and '\\' not in name and ':' not in name
    assert not set(p.parts)&{'..','node_modules','__pycache__','sources','transfer','.trash','.git'}
    assert all(not k.startswith('.') or k in {'.gitignore','.github'} for k in p.parts)
    assert p.suffix in {'.md','.tsv','.txt','.webp','.png','.jpg','.glb','.json','.js','.mjs','.css','.py','.html','.woff2','.irr','.hdr'} or name=='.gitignore',name
def family(*dirs):
    names={}
    for base in dirs:
        folder=ROOT/base
        assert folder.is_dir(),base
        for p in folder.rglob('*'):
            if p.is_file() and not p.name.startswith('.'):names[p.relative_to(ROOT).as_posix()]=p
    return names
def single(*keys):return {key:ROOT/key for key in keys}
def stamp(p):
    return dict(bytes=p.stat().st_size,sha256=digest(p))
def short(s):return s.encode('utf-8')
def describe(files):
    result={}
    for name,f in sorted(files.items()):
        checksafe(name)
        if isinstance(f,bytes):result[name]=dict(bytes=len(f),sha256=sha256(f).hexdigest())
        else:
            assert f.is_file() and not f.is_symlink() and f.resolve()==f and f.is_relative_to(ROOT)
            result[name]=stamp(f)
    return result

def sources():
    rt=family('public/models','public/textures')
    assert len(rt)==40 and 'public/models/song.glb' in rt and sum(k.endswith('.glb') for k in rt)==3
    manifest=dict(scene='汴京鳌山',files=describe(rt))
    raw=json.dumps(manifest,ensure_ascii=False,indent=2)+'\n'
    if not runtime.exists() or text(runtime)!=raw:
        pending=runtime.with_suffix('.json.new');pending.write_text(raw);os.replace(pending,runtime)
    proofs=single(*support,qa+'exchange-check.json')
    research={**family('content/research','delivery/附录/图版预览'),**single(*chapters,*reports)}
    notes='''# 汴京鳌山 · 阅读与考据

打开 [《汴京上元纪事》图文版](delivery/附录/汴京上元纪事.html) 或 [纯文字](content/story/汴京上元纪事.md)。从冬至后宣德楼前立木，读到灯节过后汴京人出城探春。18 节均附原书，插图取自三维场景。

[18 则考据](delivery/附录/汴京鳌山考据.html)按山棚、灯彩和水路排列。[引文表](content/research/汴京鳌山引文.tsv)可在表格软件中按出处、判断、机位和条目标识筛选。[专题图文](content/research/上元灯山史料核查.md)另收 10 个专题及模型预览。原文保留所据录本的繁简和异体。

[纪事引文表](content/research/上元纪事引文.tsv)列出 50 处节录，逐条指向原书。构件考据另列 8 个电子页面，含同书异本和一篇现代文章。31 处节录按来源及文字去重后为 29 条。校核时逐一匹配本地留存的录文段落，忽略标点和空白。[检查记录](data/qa/validation/notes-check.json)保留摘录和源数据摘要。未校定原刻本，未收入整站全文。请按[书目定位](content/research/书目定位.tsv)回到原书查阅。网址需要网络。

引文请注明书名、卷次、所据版本和来源。提出异文时，请保留原字和能定位的页码。引用图版请注明“三维推演”。纪事、释读与渲染图授权待定，各类古籍点校、站点和现代文章分别按原权利条件处理。
'''
    models=family('delivery/模型')
    assert len(models)==8
    view='delivery/模型/构件查看器.html'
    kit={**models,**proofs,**single(*chapters,how+'模型使用.md','content/research/汴京鳌山考据.json','delivery/licenses/ThreeJS-MIT.txt','delivery/licenses/LXGWWenKai-OFL.txt')}
    kit['README.md']=short('''# 汴京鳌山 · 可拆白模与提水机关

双击 [构件查看器](delivery/模型/构件查看器.html)，在山前、山后切换。若浏览器不支持 WebGL 2，可直接将同目录的两份 GLB 导入 Blender。

[模型与尺度](delivery/模型/模型使用.html)附正立面、俯视图与导入方法。[构件目录](delivery/模型/构件目录.tsv)以模型名和节点名定位，连接到[原文与释读](delivery/附录/汴京鳌山考据.html)。另可单独阅读[《汴京上元纪事》](delivery/附录/汴京上元纪事.html)。

GLB 是桌面交换件，未附通用 UV、游戏碰撞或可打印壳体。尺寸与机械动作包含推演。模型、渲染和自有代码授权待定。查看器使用 [Three.js](delivery/licenses/ThreeJS-MIT.txt)。匾额字形取材于[霞鹜文楷](delivery/licenses/LXGWWenKai-OFL.txt)。白象姿态参考 [Poly Haven 木雕象](https://polyhaven.com/a/carved_wooden_elephant)，按 CC0 提供。古籍所据录本见考据末尾。
''')
    credit=text(ROOT/how/'资产与授权.md').replace('../licenses/','../../delivery/licenses/').replace('../上元灯山史料核查.html','../research/汴京鳌山考据.md')
    common={'RIGHTS.md':short(template('权利说明')),how+'资产与授权.md':short(credit),**family('delivery/licenses'),
            **single('data/assets/used.json','data/assets/runtime.json','content/research/书目定位.tsv','content/research/汴京鳌山考据.md')}
    assets={**rt,**common,'README.md':short('''# 汴京鳌山 · 网页运行资源

与同版仓库配合使用。请保留原 ZIP，在仓库根目录运行以下命令。脚本核对仓库自己的资源清单，逐项验证压缩包。若已有同名文件且内容不同，会停止恢复并保留改动。

    python3 tools/restore-assets.py ../汴京鳌山-网页资源.zip

完整的交互逻辑、网页字体与封面由仓库提供。使用范围和来源见 [RIGHTS.md](RIGHTS.md)。
''')}
    files=['index.html','package.json','package-lock.json',how+'模型使用.md',qa+'stability.json',qa+'release-tests.json']
    scripts='audit-web.mjs check.mjs check-ground.mjs check-exchange.mjs kit-page.mjs kit-view.js kit-view.css kit-geometry.mjs model-kit.mjs preview-kit.py kit-docs.py kit-projection.py offline.mjs research.py catalog.py restore-assets.py viewer-text.mjs font.py title-font.py bake-motion.mjs walk-map.mjs story-book.py'.split()
    github={**common,**research,**proofs,**family('src','art/cinema','public/fonts','public/stills'),**models,
            **single(*files,*['tools/'+s for s in scripts])}
    del github[view]
    for name,key in [('README.md','仓库首页'),('README.en.md','英文简介'),('CONTRIBUTING.md','贡献说明'),('.github/ISSUE_TEMPLATE/correction.md','勘误')]:
        github[name]=short(template(key))
    github['.gitignore']=short('''.DS_Store
node_modules/
__pycache__/
*.pyc
.trash/
.env
.env.*
*.zip
*.blend
*.blend1
*.mp4
/public/models/
/public/textures/
/delivery/上元灯录.html
/delivery/viewer/
/delivery/模型/构件查看器.html
/data/sources/
/data/qa/kinematics.json
/data/qa/validation/hoist-path.json
/data/qa/validation/offline-report.json
/data/qa/validation/single-manifest.json
/data/qa/validation/exchange/*.glb
/data/qa/validation/exchange/*.png
/data/qa/validation/exchange/projections/*.png
/data/qa/validation/exchange/projections/*.webp
''')
    return dict(zip(payload,[{**research,'README.md':short(notes)},kit,assets,github]))

def write_check(tmp,kind,files):
    prefix=file+kind
    path=tmp/(prefix+'.zip')
    table=describe(files)
    assert len({unicodedata.normalize('NFC',k).casefold() for k in table})==len(table)
    if kind=='GitHub候选':
        assert all(v['bytes']<25*1024**2 for v in table.values())
        assert all(not k.startswith(('public/models/','public/textures/')) for k in table)
        assert 'LICENSE' not in table
    hashes=''.join(v['sha256']+'  '+key+'\n' for key,v in table.items()).encode()
    indexed={**files,'SHA256SUMS.txt':hashes}
    with zipfile.ZipFile(path,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for key,f in sorted(indexed.items()):
            entry=zipfile.ZipInfo(prefix+'/'+key,(2026,12,23,0,0,0))
            entry.external_attr=0o100644<<16
            entry.compress_type=zipfile.ZIP_STORED if key.endswith(('.png','.jpg','.webp','.woff2')) else zipfile.ZIP_DEFLATED
            z.writestr(entry,f if isinstance(f,bytes) else f.read_bytes())
    unpack=tmp/'proof'
    with zipfile.ZipFile(path) as z:
        assert sorted(z.namelist())==[prefix+'/'+k for k in sorted(indexed)] and z.testzip() is None
        z.extractall(unpack)
    base=unpack/prefix
    for key,meta in table.items():
        p=base/key
        assert stamp(p)==meta,key
        content_check(p)
        if p.suffix=='.md' or (p.suffix=='.html' and p.stat().st_size<3000000):
            doc=BeautifulSoup(links.render(text(p)) if p.suffix=='.md' else text(p),'html.parser')
            for item in doc.select('a[href],img[src]'):
                url=item.get('href') or item['src']
                if url.startswith(('https://','data:','#')):continue
                ref=(p.parent/unquote(url.split('#')[0].split('?')[0])).resolve()
                assert ref.is_relative_to(base) and (ref.is_file() or (item.name=='a' and ref.is_dir() and any(ref.iterdir()))),(p.name,url)
    assert (base/'SHA256SUMS.txt').read_bytes()==hashes
    assert path.stat().st_size<2*1024**3
    result=dict(filename=path.name,entries=len(indexed),largest=max(table,key=lambda k:table[k]['bytes']),largestBytes=max(v['bytes'] for v in table.values()),**stamp(path))
    print('通过清单、路径、链接及内容检查',kind,result,flush=True)
    return result

def prove(tmp):
    root=tmp/'proof'/(file+'GitHub候选')
    zipfile_path=tmp/(file+'网页资源.zip')
    def run(*args):
        print('解包重建',' '.join(str(a) for a in args),flush=True)
        subprocess.run(args,check=True,cwd=root)
    run('npm','ci','--offline','--no-audit','--no-fund')
    run(sys.executable,'tools/catalog.py')
    run(sys.executable,'tools/research.py','--verify')
    run(sys.executable,'tools/story-book.py')
    run(sys.executable,'tools/kit-docs.py','--index-only')
    run('node','tools/check-exchange.mjs')
    assert not read(root/qa/'exchange-check.json')['checkedAgainstFull']
    run('node','tools/kit-page.mjs')
    for k in ['delivery/模型/构件查看器.html','delivery/模型/构件目录.tsv',*chapters]:
        assert digest(root/k)==digest(ROOT/k),k
    run(sys.executable,'tools/restore-assets.py',zipfile_path)
    run(sys.executable,'tools/restore-assets.py')
    run('node','tools/check-exchange.mjs')
    assert read(root/qa/'exchange-check.json')==read(ROOT/qa/'exchange-check.json')
    run('npm','test')
    run('npm','run','offline')
    run('npm','run','build')
    run('node','tools/audit-web.mjs')
    assert digest(root/'delivery/上元灯录.html')==digest(D/'上元灯录.html')
    # 仅在解包检查用的临时目录，验证同名文件冲突会保留改动。
    changed=root/'public/models/kit.json'
    marker=b'{"test":"local change"}\n'
    changed.write_bytes(marker)
    res=subprocess.run([sys.executable,'tools/restore-assets.py',zipfile_path],capture_output=True,cwd=root)
    assert res.returncode!=0 and '本地文件已改动' in res.stderr.decode() and changed.read_bytes()==marker
    print('网页、构件页、图文版、构件表重建一致。资源冲突保护通过。',flush=True)
    return dict(offline=digest(D/'上元灯录.html'),models=digest(D/'模型/构件查看器.html'),story=digest(D/'附录/汴京上元纪事.html'),runtime=len(read(runtime)['files']),keepsModifiedFiles=True)
def main():
    assert __debug__,'请启用 Python 断言'
    TEMP.mkdir(parents=True,exist_ok=True)
    packs=sources()
    if '--manifest-only' in sys.argv:return
    with TemporaryDirectory(dir=TEMP,prefix='public-') as tmp:
        work=Path(tmp)
        archives={k:write_check(work,k,v) for k,v in packs.items()}
        checked=prove(work)
        status=dict(scene='汴京鳌山',archives=archives,reconstruction=checked,published=False,licenseSelected=False)
        for v in archives.values():os.replace(work/v['filename'],D/v['filename'])
        (QA/'public-pack.json').write_text(json.dumps(status,ensure_ascii=False,indent=2)+'\n')
        print('四套候选文件验证完成。')
if __name__=='__main__':main()
