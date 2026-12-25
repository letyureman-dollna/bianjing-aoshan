"""按仓库内的清单从本地下载包取出三维场景，不解压无关文件，不替换已修改的资源。"""
from hashlib import sha256
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory
import json, os, sys, zipfile

ROOT=Path(__file__).resolve().parents[1]
def require(ok,msg):
    if not ok:raise ValueError(msg)
def read_file(f):
    h=sha256()
    with f.open('rb') as src:
        while b:=src.read(1024*1024):h.update(b)
    return dict(bytes=f.stat().st_size,sha256=h.hexdigest())
def restore(file):
    table=json.loads((ROOT/'data/assets/runtime.json').read_text(encoding='utf-8'))['files']
    missing={}
    for key,meta in table.items():
        path=PurePosixPath(key)
        require(len(path.parts)==3 and path.as_posix()==key and path.parts[0]=='public' and path.parts[1] in ('models','textures') and '\\' not in key and ':' not in key and not path.name.startswith('.'),key)
        dest=ROOT/key
        require(dest.resolve()==dest and not dest.is_symlink(),'目录或文件不应是符号链接。'+key)
        if dest.exists():
            require(dest.is_file() and read_file(dest)==meta,'本地文件已改动，已保留原件。请在干净的目录恢复。'+key)
        else:missing[key]=dest
    if not missing:
        print('全部',len(table),'个运行资源与清单相符。');return
    if file is None:raise ValueError(f'缺少 {len(missing)} 个文件。请指定配套的网页资源 ZIP。')
    with zipfile.ZipFile(file) as z, TemporaryDirectory(prefix='.runtime-',dir=ROOT) as tmp:
        named={}
        for entry in z.infolist():
            parts=entry.filename.split('/')
            if len(parts)==4 and parts[0] in ('汴京鳌山-网页资源','汴京鳌山-工程'):parts=parts[1:]
            name='/'.join(parts)
            if name not in missing:continue
            require(name not in named and entry.file_size==table[name]['bytes'],'重复或大小不符。'+name)
            named[name]=entry
        require(set(named)==set(missing),'资源包缺项或版本不符。')
        for name in missing:
            out=Path(tmp)/name
            out.parent.mkdir(parents=True,exist_ok=True)
            h=sha256()
            with z.open(named[name]) as src,out.open('xb') as dst:
                while chunk:=src.read(1024*1024):
                    dst.write(chunk);h.update(chunk)
            require(h.hexdigest()==table[name]['sha256'] and out.stat().st_size==table[name]['bytes'],'资源摘要不符。'+name)
        for name,dest in missing.items():
            dest.parent.mkdir(parents=True,exist_ok=True)
            require(dest.resolve()==dest and not dest.is_symlink(),'路径发生变化。'+name)
            os.link(Path(tmp)/name,dest)
    print('已恢复',len(missing),'个文件，原有',len(table)-len(missing),'个文件未改动。')
if __name__=='__main__':
    try:
        if len(sys.argv)>2:raise ValueError('用法　python3 tools/restore-assets.py ../汴京鳌山-网页资源.zip')
        restore(Path(sys.argv[1]) if len(sys.argv)>1 else None)
    except (ValueError,OSError,zipfile.BadZipFile) as ex:
        raise SystemExit(str(ex)) from None
