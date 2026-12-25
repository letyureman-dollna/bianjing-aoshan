"""本地成片的文件读写、字幕时刻与摘要核验。"""
from pathlib import Path
from hashlib import sha256
import json,os,shutil,subprocess as sp

def read(path):return json.loads(path.read_text())
def digest(p):
    with p.open('rb') as r:
        h=sha256()
        while b:=r.read(2**20):h.update(b)
        return h.hexdigest()
def retire(p):
    if p.is_file() or p.is_symlink():p.unlink()
def send(src,out):
    out.parent.mkdir(exist_ok=True,parents=True)
    if out.exists() and digest(src)==digest(out):return
    pending=out.with_name(out.name+'.partial')
    retire(pending)
    try:os.link(src,pending)
    except OSError:shutil.copy2(src,pending)
    assert digest(pending)==digest(src)
    os.replace(pending,out)
def log(path,value):
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')
def stamp(sec):
    n=round(sec*1000)
    return '%02d:%02d:%02d,%03d'%(n//3600000,n//60000%60,n//1000%60,n%1000)
def probe(p,*options):
    return json.loads(sp.check_output(['ffprobe','-v','error',*options,'-of','json',str(p)]))
