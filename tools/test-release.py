"""对实际单文件成品做无网络 GPU 回读。在已配置的制作机运行，不启动浏览器。"""
from pathlib import Path
from hashlib import sha256
import os,sys,subprocess as sp,json
ROOT=Path(__file__).resolve().parents[1];os.chdir(ROOT)
qa=ROOT/'data/qa/validation'
qa.mkdir(parents=True,exist_ok=True)
sha=sha256(Path('delivery/上元灯录.html').read_bytes()).hexdigest()
blocks=len(json.loads((qa/'single-manifest.json').read_text()))
samples=['water 1 181','tip 0 150','water 1 82','water 0 244','tip 1 150']
def run(name,query,num,copy=False):
    folder='release-'+name
    log=qa/(folder+'.log')
    record=qa/folder/'results.json'
    args='embedded&folder='+folder+'&'+query
    def complete():
        d=json.loads(record.read_text())
        assert d['offline']['hash']==sha and not d['errors'] and len(d['views'])==num and d['offline']['blocks']==blocks
        assert all(v['error']==0 for v in d['views'])
        assert 'complete '+str(num)+' frames []' in log.read_text()
        if 'walking' in query:assert d['street']['routes']==30
        if 'photograph' in query:
            q=d['photo'];image=(qa/folder/'picture.png').read_bytes()
            assert q['samples']==16 and q['bytes']==len(image) and image[:8]==b'\x89PNG\r\n\x1a\n'
            assert len({p[0] for p in q['offsets']})==len({p[1] for p in q['offsets']})==16
        return dict(query=query,actions=len(d['actions']),frames=len(d['views']),renderer=d['renderer'],
               minDev=min(v['dev'] for v in d['views']),meanRange=[min(v['mean'] for v in d['views']),max(v['mean'] for v in d['views'])],street=d.get('street'))
    if 'again' not in sys.argv and log.exists() and record.exists() and log.read_text().splitlines()[0]==args:
        try:
            result=complete()
            print('沿用同版检查',name,num,flush=True);return result
        except Exception:pass
    print('开始检查',name,num,flush=True)
    with log.open('w') as out:
        print(args,file=out,flush=True)
        code=sp.call(['node','tools/gpu-check.mjs',args],stdout=out,stderr=sp.STDOUT)
    if code:
        print('\n'.join(line[:240] for line in log.read_text().splitlines()[-20:]),flush=True)
        raise ValueError(name+' 未通过检查')
    result=complete()
    print('通过',name,num,result['actions'],flush=True)
    return result
results={}
for label,q,n in [
  ('intro','introTest&w=1280&h=720',6),
  ('intro-narrow','introTest&w=390&h=844',6),
  ('eaves','scene=song&view=0&detail=sg-brooch&craftTest=all&w=1280&h=720',18),
  ('eaves-portrait','scene=song&view=0&detail=sg-spool&craftTest=all&w=430&h=886',18),
  ('closeups','scene=song&view=3&detail=dragon-west&closeups&w=1280&h=720',35),
  ('dragons-portrait','scene=song&view=3&detail=dragon-pair&dragons&closeups&w=430&h=886',8),
  ('walk','scene=song&walk=1&walking&walkTest&w=1280&h=720',6),
  ('reduced','scene=song&walk=3&walkTest&w=430&h=886',6),
  ('stage','scene=song&all&controls&w=960&h=540',14),
  ('portrait','scene=song&all&w=430&h=886',10),
  ('shutter-water','scene=song&view=1&photograph&w=1280&h=720',1),
  ('shutter-letter','scene=song&view=0&detail=sg-inscription&photograph&quick&w=808&h=1260',1),
  ('shutter-street','scene=song&walk=3&photograph&w=1184&h=832',1),
  ('guide','scene=song&tour=all&w=704&h=396',13)]:
    results[label]=run(label,q,n)
for n,line in enumerate(samples,1):
    name,side,frame=line.split()
    scene='song'
    q=f'scene={scene}&pair={name}&side={side}&frame={frame}&w=768&h=432'
    tag='via-%02d'%n
    results[tag]=run(tag,q,1)
assert sha256(Path('delivery/上元灯录.html').read_bytes()).hexdigest()==sha
summary=dict(sha256=sha,frames=sum(s['frames'] for s in results.values()),actions=sum(s['actions'] for s in results.values()),cases=results)
(qa/'release-tests.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
print('合计',len(results),'组',summary['frames'],'幅',summary['actions'],'项',sha,flush=True)
