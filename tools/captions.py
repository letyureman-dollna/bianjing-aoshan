"""单独的 MP4 字幕轨可以开关。"""
from struct import unpack
import json,subprocess as sp
def probe(f,*fields):
    return json.loads(sp.check_output(['ffprobe','-v','error',*fields,'-of','json',str(f)]))
def optional_track(f):
    # MP4 封装器会自动启用唯一字幕轨。按轨道编号只清除它的 tkhd 启用位。
    subs=probe(f,'-select_streams','s','-show_streams')['streams']
    assert len(subs)==1 and subs[0]['codec_name']=='mov_text'
    if not subs[0]['disposition']['default']:return
    target=int(subs[0]['id'],0)
    offsets=[]
    with f.open('r+b') as fd:
        def boxes(start,end,path=()):
            point=start
            while point+8<=end:
                fd.seek(point)
                n,kind=unpack('>I4s',fd.read(8))
                if n==1:n=unpack('>Q',fd.read(8))[0]
                if n==0:n=end-point
                content=fd.tell()
                assert content<=point+n<=end
                if (*path,kind) in [(b'moov',),(b'moov',b'trak')]:
                    boxes(content,point+n,(*path,kind))
                if (*path,kind)==(b'moov',b'trak',b'tkhd'):
                    version=fd.read(1)[0]
                    assert version in (0,1)
                    fd.seek(content+(20 if version else 12))
                    ident=unpack('>I',fd.read(4))[0]
                    if ident==target:offsets.append(content+3)
                point+=n
        boxes(0,f.stat().st_size)
        assert len(offsets)==1
        fd.seek(offsets[0]);flag=fd.read(1)[0]
        fd.seek(offsets[0]);fd.write(bytes([flag&0xfe]))
