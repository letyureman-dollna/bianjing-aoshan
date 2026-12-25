"""按源模型去重，再与汴京 Blender 实际安放的构件、灯身和灯阵逐项核对。"""
import json
from collections import Counter
from pathlib import Path

root=Path(__file__).resolve().parents[1]
qa=root/'data/qa/validation'
names=('song',)

def count(key):
    content=json.loads((root/'public/models'/(key+'.json')).read_text())
    info=content['info']
    frames=info.get('eaves',{})
    counts=Counter()
    for section in frames.values():
        for kind,poses in section['joints'].items():
            counts[kind]+=len(poses)*len(section['locations'])
    counts['placements']=sum(counts.values())
    counts['roofs']=sum(len(frames[q['part']]['locations']) for q in info.get('roofs',[]))
    counts['lamps']=len(content['lamps'])
    counts['seated']=len(info.get('seated',[]))
    counts['wick']=len(set(info.get('sconces',[])) | set(info.get('crestFlames',[])))
    counts['cup']=sum(p[-1] in (3,4) for p in content['points'])
    counts['stay']=sum(bool(x) for x in info.get('wickArms',[]))
    return counts

def verify(transfer=False):
    records={k:count(k) for k in ('city',*names)}
    total=sum(records.values(),Counter())
    maximum={'offset':0,'basis':0}
    copies=json.loads((qa/'transfer-check.json').read_text())['projects'] if transfer else {}
    for k in names:
        c=records[k].copy()
        c+=records['city']
        scene=json.loads((qa/('blend-'+k+'.json')).read_text())['craft']
        if transfer:assert scene==copies[k]['craft'],k
        for name in ('lamps','seated','roofs','placements'):
            assert scene[name]==c[name],(k,name,scene[name],c[name])
        for name,n in scene['series'].items():
            assert c[name]==n,(k,name,n,c[name])
        for name,row in scene['alignment'].items():
            assert c[name]==row['count']
            for metric in maximum:
                maximum[metric]=max(maximum[metric],row[metric])
        assert sum(q['count'] for q in scene['alignment'].values())==scene['placements']
    assert total['cup']==total['stay']
    return {'sources':records,'unique':total,'precision':maximum}

if __name__=='__main__':
    result=verify(True)
    (qa/'inventory.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(result['unique'],result['precision'])
