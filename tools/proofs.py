"""生成图册嵌图及画廊缩略图，检查渲染图规格与完整性。"""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageStat
from hashlib import sha256
import json,subprocess as sp
root=Path(__file__).resolve().parents[1]
dest=root/'delivery'
qa=root/'data/qa/validation'
thumbs=dest/'附录/图版预览'
plates=qa/'print'
for p in thumbs,plates:p.mkdir(exist_ok=True,parents=True)
def process(p):
    with Image.open(p) as im:
        assert im.size==(3840,2160) and im.mode=='RGB',p
        im.load()
        d=ImageStat.Stat(im)
        assert min(d.stddev)>5 and min(d.mean)>2
        mean=[round(x,1) for x in d.mean]
    web=thumbs/(p.stem+'.webp')
    photo=plates/(p.stem+'.jpg')
    if not photo.exists() or photo.stat().st_mtime<p.stat().st_mtime:
        sp.run(['ffmpeg','-loglevel','error','-nostdin','-y','-i',str(p),'-filter_threads','1','-threads','1','-vf','scale=1760:990:flags=lanczos:out_range=full','-frames:v','1','-q:v','3','-pix_fmt','yuvj444p',str(photo)],check=True)
    if not web.exists() or web.stat().st_mtime<p.stat().st_mtime:
        sp.run(['cwebp','-quiet',str(p),'-resize','704','396','-m','5','-q','82','-o',str(web)],check=True)
    for f,size in [(photo,(1760,990)),(web,(704,396))]:
        with Image.open(f) as im:assert im.size==size;im.load()
    return dict(path='stills/'+p.name,w=3840,h=2160,mean=mean,sha256=sha256(p.read_bytes()).hexdigest(),size=p.stat().st_size)
if __name__=='__main__':
    with ThreadPoolExecutor(3) as workers:
        results=list(workers.map(process,sorted((dest/'stills').glob('*.png'))))
    assert len(results)==len({q['sha256'] for q in results})
    (qa/'print.json').write_text(json.dumps(results,ensure_ascii=False,indent=2))
    print(len(results),'幅 4K 图，完整解码，无重复。',sum(s['size'] for s in results))

