"""为交流包生成 Blender 副本。仅处理固定长度的路径字段和末尾空隙，保留所有数据块的大小和地址。
输入须为 Blender 的可寻址 Zstandard 帧流。改动帧重压，原始工程不写入。
"""
from pathlib import Path
from hashlib import sha256
import json,re,subprocess as sp,struct,sys
ROOT=Path(__file__).resolve().parents[1]
HOME=Path.home()
CACHE=ROOT/'data/qa/validation/transfer'
def digest(b):return sha256(b).hexdigest()
def zero_pad(new,old):
    assert len(new)<=len(old)
    return new+b'\0'*(len(old)-len(new))
def fix(blob):
    b=bytearray(blob)
    changes=[]
    path=str(ROOT).encode()
    home=str(HOME).encode()
    for match in re.finditer(re.escape(home)+b'\0',blob):
        i=match.start()
        b[i:i+len(home)]=zero_pad(b'//',home);changes.append(('filebrowser',i,len(home)))
    marker=('/'+ROOT.name+'/').encode()
    # Blender 有时会在相对路径的 NUL 后保留旧字符串的尾段。
    for m in re.finditer(re.escape(marker),blob):
        start=m.start()
        a=blob.rfind(b'\0',max(0,start-1024),start)+1
        end=blob.find(b'\0',start)
        if not a or end==-1 or end-a>=1024:continue
        src=blob[a:end]
        if src.startswith(path+b'/art/blender/') and src.endswith(b'-parts.blend'):
            target=b'//../art/blender/'+src.split(b'/')[-1]
            kind='origin'
        elif any(sub in src for sub in (b'/public/textures/',b'/delivery/stills/',b'/art/maps/',b'/data/qa/',b'/art/blender/')):
            # 只清理相对路径之后确定属于缓冲区空隙的旧尾段。
            assert not src.startswith((b'//',b'/Users/',b'/home/')),repr(src)
            before=blob[blob.rfind(b'\0',max(0,a-1024),a-1)+1:a-1]
            if not before.startswith(b'//'):
                preceding=blob[max(0,a-190):a-1].split(b'\0')
                if not any(z.startswith(b'//textures/') and z.split(b'/')[-1]==src.split(b'/')[-1] for z in preceding[-3:]):
                    raise ValueError((a,before[:89],src[:96]))
            target=b'';kind='padding'
        else:continue
        b[a:end]=zero_pad(target,src)
        changes.append((kind,a,len(src)))
    assert len(b)==len(blob) and b[:17]==blob[:17] and b[-32:]==blob[-32:]
    assert not any(z in b for z in (home,path,b'/Users/',b'/var/folders/',b'/.codex/')), '仍有本地绝对路径'
    areas=sorted([(a,a+n) for _,a,n in changes])
    assert all(a[1]<=b[0] for a,b in zip(areas,areas[1:]))
    return bytes(b),{k:sum(typ==k for typ,_,_ in changes) for k in ('filebrowser','origin','padding')}
def compress(src,plain,new):
    n,flags,magic=struct.unpack('<IBI',src[-9:])
    assert magic==0x8f92eab1 and flags==0 and 0<n<65536
    start=len(src)-n*8-17
    tag,siz=struct.unpack_from('<II',src,start)
    assert tag==0x184d2a5e and siz==n*8+9
    table=[];output=[];p=0;k=0
    for i in range(n):
        a,b=struct.unpack_from('<II',src,start+8+8*i)
        replacement=new[k:k+b]
        if replacement==plain[k:k+b]:part=src[p:p+a]
        else:part=sp.check_output(['zstd','-q','-4','-c','-T1','--stream-size='+str(b)],input=replacement)
        assert part.startswith(b'\x28\xb5\x2f\xfd')
        table.append(struct.pack('<II',len(part),b));output.append(part)
        k+=b;p+=a
    assert k==len(plain) and p==start
    dst=b''.join([*output,src[start:start+8],*table,src[-9:]])
    assert sp.check_output(['zstd','-dqc'],input=dst)==new
    return dst
def process(f):
    rel=f.relative_to(ROOT)
    out=CACHE/rel
    out.parent.mkdir(parents=True,exist_ok=True)
    meta=out.with_suffix('.json')
    src=f.read_bytes();sha=digest(src)
    if meta.exists() and out.exists():
        row=json.loads(meta.read_text())
        if row['original']==sha and digest(out.read_bytes())==row['copy']:return row
    z=sp.check_output(['zstd','-dqc'],input=src)
    assert z.startswith(b'BLENDER17-01v0502')
    fixed,fields=fix(z)
    dst=compress(src,z,fixed) if z!=fixed else src
    row=dict(file=rel.as_posix(),original=sha,copy=digest(dst),changed=fields,bytes=len(dst))
    out.write_bytes(dst)
    meta.write_text(json.dumps(row,indent=2))
    return row
if __name__=='__main__':
    paths=sorted((ROOT/'art/blender').glob('*-parts.blend'))+sorted((ROOT/'delivery').glob('*.blend'))
    assert {x.name for x in paths}=={'song.blend','kit-parts.blend','city-parts.blend','song-parts.blend'}
    for p in paths:
        record=process(p)
        print(p.name,record['bytes'],record['changed'],flush=True)

