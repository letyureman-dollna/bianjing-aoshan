"""把马善政楷书的四个标题字做成随作品分发的改名子集。"""
from pathlib import Path
from hashlib import sha256
import sys
from fontTools import subset
from fontTools.ttLib import TTFont

root=Path(__file__).resolve().parents[1]
target=root/'public/fonts/bianjing.woff2'
if len(sys.argv)>1:
    path=Path(sys.argv[1])
    t=TTFont(path,recalcTimestamp=False)
    assert t['name'].getDebugName(1)=='Ma Shan Zheng'
    options=subset.Options()
    options.hinting=False
    options.name_IDs=[0,1,2,3,4,5,6,13,14]
    sub=subset.Subsetter(options)
    sub.populate(text='汴京鳌山')
    sub.subset(t)
    names={1:'Bianjing Ink',3:'Bianjing-Ink-1.0',4:'Bianjing Ink',6:'BianjingInk-Regular',16:'Bianjing Ink',17:'Regular'}
    for item in t['name'].names:
        if item.nameID in names:item.string=names[item.nameID].encode(item.getEncoding())
    t.flavor='woff2'
    t.save(target)
font=TTFont(target)
assert font['name'].getDebugName(1)=='Bianjing Ink'
assert set(font.getBestCmap())==set(map(ord,'汴京鳌山'))
assert 'Ma Shan Zheng' in (root/'delivery/licenses/MaShanZheng-OFL.txt').read_text()
print('题字',target.name,target.stat().st_size,sha256(target.read_bytes()).hexdigest())
