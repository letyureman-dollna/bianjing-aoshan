"""汴京鳌山的可编辑工程。仅收录有明确用途的项目文件，解包复核后替换交付包。"""
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory
from hashlib import sha256
import json, os, sys, subprocess as sp, unicodedata, zipfile

ROOT=Path(__file__).resolve().parents[1]
QA=ROOT/'data/qa/validation'
TEMP=ROOT/'data/qa/song'
TAG='汴京鳌山-工程'
TARGET=ROOT/'delivery'/(TAG+'.zip')
REPORT='data/qa/validation/工程文件清单.json'
BLENDS=['delivery/song.blend',*['art/blender/'+n+'-parts.blend' for n in ('kit','city','song')]]
DIRECTORIES=['src','public','art/book','art/cinema','art/maps','art/paint','art/library/carved_wooden_elephant',
             'content/research','content/story','content/guide','delivery/licenses','delivery/模型',
             'delivery/附录/图版预览','data/assets/motion']
SINGLES=['index.html','package.json','package-lock.json','delivery/上元灯录.html','art/library/御街手灯.glb',
         'data/assets/SourceHanSerif-license.txt','data/qa/native/package.json','data/qa/native/package-lock.json',
         'data/qa/kinematics.json','tools/requirements.txt','delivery/附录/汴京上元纪事.html',
         'delivery/附录/汴京鳌山考据.html','delivery/附录/开放指南.html']
ASSETS=['carved_wooden_elephant','crepe_satin','lacquered_cherry_wood','marble_cliff_02','monastery_stone_floor',
        'rough_wood','rusty_metal_03','sky','studies','used','runtime']
RECORDS=['single-manifest','transfer-check','inventory','hoist-stack','citations','release-tests','offline-report',
         'notes-check','stability','exchange-check','exchange/blend-proof','exchange/Aoshan-White-report',
         'exchange/Aoshan-Hoist-report','exchange/projections/scale']
SKIP={'assets.mjs','sky.mjs','inspect_library.py','compare-frames.py','compare-lens.js'}
KINDS={'.py','.js','.mjs','.css','.cpp','.md','.json','.tsv','.svg','.txt','.html','.gltf','.bin','.glb',
       '.blend','.irr','.f32','.hdr','.jpg','.png','.webp','.woff2','.ttf'}
def read(path):
    return json.loads(path.read_text(encoding='utf-8'))
def digest(path):
    h=sha256()
    with path.open('rb') as f:
        while block:=f.read(2**20):h.update(block)
    return h.hexdigest()
def check_name(key):
    path=PurePosixPath(key)
    assert path.as_posix()==key and not path.is_absolute() and '\\' not in key and ':' not in key,key
    assert not any(p.startswith('.') or p in {'node_modules','__pycache__'} for p in path.parts),key
    assert path.suffix.lower() in KINDS and path.name not in SKIP,key
    assert not key.startswith(('data/sources/','data/qa/validation/transfer/')),key
def files():
    paths=[ROOT/f for f in SINGLES]
    paths += [ROOT/'data/assets'/(key+'.json') for key in ASSETS]
    paths += [QA/(key+'.json') for key in RECORDS]
    for folder in DIRECTORIES:
        group=[p for p in (ROOT/folder).rglob('*') if p.is_file() and not p.name.startswith('.')]
        assert group,folder
        paths+=group
    paths += [p for p in (ROOT/'tools').iterdir() if p.suffix in {'.mjs','.py','.js','.css','.cpp'} and p.name not in SKIP]
    selected={p.relative_to(ROOT).as_posix():p for p in paths}
    assert len(selected)==len(paths)
    checked=read(QA/'transfer-check.json')
    assert set(checked['sha256'])==set(BLENDS) and list(checked['projects'])==['song']
    for name in BLENDS:
        source=QA/'transfer'/name
        row=read(source.with_suffix('.json'))
        assert row['file']==name and row['copy']==checked['sha256'][name]
        assert row['original']==digest(ROOT/name) and row['copy']==digest(source),name
        selected[name]=source
    page=digest(selected['delivery/上元灯录.html'])
    assert page==read(QA/'release-tests.json')['sha256']==read(QA/'offline-report.json')['offline']['sha256']
    assert page==read(QA/'stability.json')['sha256']
    stats=read(QA/'notes-check.json')['counts']
    assert stats['citations']==31 and stats['chronicle']==18 and stats['chronicleCitations']==50 and stats['inlineQuotes']==31
    for v in read(ROOT/'delivery/模型/parts.json')['models']:
        assert digest(ROOT/'delivery/模型'/v['file'])==v['sha256']
    assert set(p.stem for p in (ROOT/'public/models').glob('*.glb'))=={'song','kit','city'}
    assert set(p.stem for p in (ROOT/'public/stills').glob('*.webp'))=={'song'}
    assert len({unicodedata.normalize('NFC',k).casefold() for k in selected})==len(selected)
    for key,p in sorted(selected.items()):
        check_name(key)
        assert p.is_file() and p.resolve()==p and p.stat().st_size>0,key
        yield key,p
def content_check(path):
    # 仅检测当前账户的本地目录和元数据，避免把制作机器的路径一并交给读者。
    needles=[str(Path.home()).encode(),str(ROOT).encode(),b'com~apple~'+b'CloudDocs',b'file:///'+str(Path.home()).lstrip('/').encode()]
    size=max(map(len,needles))
    carry=b''
    with path.open('rb') as stream:
        while buf:=stream.read(2**20):
            block=carry+buf
            assert not any(t in block for t in needles),path.name
            carry=block[-size:]
def compress(target):
    table={}
    with zipfile.ZipFile(target,'w',allowZip64=True,compresslevel=6) as z:
        for key,path in files():
            info=zipfile.ZipInfo(TAG+'/'+key,(2026,12,22,0,0,0))
            info.external_attr=0o100644<<16
            info.compress_type=zipfile.ZIP_STORED if path.suffix in {'.blend','.jpg','.webp','.png','.woff2'} else zipfile.ZIP_DEFLATED
            h=sha256()
            with z.open(info,'w') as out,path.open('rb') as src:
                while buf:=src.read(2**20):out.write(buf);h.update(buf)
            table[key]=dict(bytes=path.stat().st_size,sha256=h.hexdigest())
        info=zipfile.ZipInfo(TAG+'/'+REPORT,(2026,12,22,0,0,0))
        info.external_attr=0o100644<<16
        z.writestr(info,json.dumps(dict(scene='汴京鳌山',files=table),ensure_ascii=False,indent=2)+'\n')
    print('入包',len(table),'份文件，另附校验清单',target.stat().st_size,flush=True)
def proof(archive,dest,build):
    root=dest/TAG
    with zipfile.ZipFile(archive) as z:
        names=z.namelist()
        table=json.loads(z.read(TAG+'/'+REPORT))['files']
        assert len(set(names))==len(names)==len(table)+1
        assert set(names)=={TAG+'/'+x for x in [*table,REPORT]}
        for name in names:check_name(name)
        assert z.testzip() is None
        z.extractall(dest)
    for key,record in table.items():
        f=root/key
        assert f.stat().st_size==record['bytes'] and digest(f)==record['sha256'],key
        content_check(f)
    assert set(k for k in table if k.endswith('.blend'))==set(BLENDS)
    print('通过解包校验',len(table),flush=True)
    if build:
        def run(*args):
            print('执行',' '.join(args),flush=True)
            sp.run(args,cwd=root,check=True)
        run('npm','ci','--offline','--no-audit','--no-fund')
        run('npm','test')
        run(sys.executable,'tools/catalog.py')
        run(sys.executable,'tools/research.py','--verify')
        run(sys.executable,'tools/restore-assets.py')
        run(sys.executable,'tools/story-book.py')
        run(sys.executable,'tools/kit-docs.py','--index-only')
        run('node','tools/check-exchange.mjs')
        run('node','tools/kit-page.mjs')
        for key in ['delivery/模型/构件查看器.html','delivery/模型/构件目录.tsv','delivery/附录/汴京上元纪事.html']:
            assert digest(root/key)==table[key]['sha256'],key
        run(sys.executable,'tools/credits.py')
        run('npm','run','offline')
        run('npm','run','build')
        run('node','tools/audit-web.mjs')
        assert digest(root/'delivery/上元灯录.html')==table['delivery/上元灯录.html']['sha256']
        run('blender','-b','--factory-startup','--python-exit-code','1','--python','tools/verify-blend.py','--','song')
        model=read(root/'data/qa/validation/blend-song.json')
        assert model['bytes']==table['delivery/song.blend']['bytes']
        assert len(model['cameras'])==63 and not model['missing'] and not model['external_libraries']
    return dict(archive=TARGET.name,bytes=archive.stat().st_size,sha256=digest(archive),entries=len(table)+1,
                documents=sum(v['bytes'] for v in table.values()),rebuilt=build)
def main():
    assert __debug__, '请启用 Python 断言'
    TEMP.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(dir=TEMP,prefix='check-') as folder:
        base=Path(folder)
        reuse='--check' in sys.argv
        candidate=TARGET if reuse else base/TARGET.name
        if not reuse:compress(candidate)
        status=proof(candidate,base/'unpacked','--build' in sys.argv)
        if not reuse:os.replace(candidate,TARGET)
        (QA/'project-package.json').write_text(json.dumps(status,ensure_ascii=False,indent=2)+'\n')
        print(status)
if __name__=='__main__':main()
