"""仅将正文用到的字形打包，衍生字体改名以遵守 OFL 保留名称约定。"""
from pathlib import Path
from subprocess import check_output
from fontTools.ttLib import TTFont
from fontTools import subset
root=Path(__file__).resolve().parents[1]
font=Path.home()/'Library/Fonts/SourceHanSerifCN-Medium.otf'
text=check_output(['node','tools/viewer-text.mjs'],cwd=root,encoding='utf8')
text+='贮水木柜引水管汴京鳌山门道灯火梁格平棊'+''.join(chr(i) for i in range(32,127))+'，。①②③④⑤　·％°×'
out=root/'public/fonts/shangyuan.woff2'
if not font.is_file():
    if not out.exists():raise FileNotFoundError('需要思源宋体原字库，或保留项目自带的改名子集。')
    t=TTFont(out)
    assert t['name'].getDebugName(1)=='Shangyuan'
    cmap=t.getBestCmap()
    missing={c for c in text if '\u3400'<=c<='\u9fff' and ord(c) not in cmap}
    if missing:raise ValueError('改名子集缺字，请安装思源宋体后再运行。'+''.join(sorted(missing)))
    print('沿用现有字库',len(cmap),out.stat().st_size)
    raise SystemExit(0)
t=TTFont(font,recalcTimestamp=False)
cfg=subset.Options()
cfg.name_IDs=[0,1,2,3,4,5,6,13,14]
cfg.hinting=False
cfg.layout_features=['palt','kern','locl']
sub=subset.Subsetter(options=cfg);sub.populate(text=text);sub.subset(t)
for rec in t['name'].names:
    if rec.nameID in (1,3,4,6,16,17):
        title={1:'Shangyuan',3:'SY-Serif-1.0',4:'Shangyuan Regular',6:'Shangyuan-Regular',16:'Shangyuan',17:'Regular'}[rec.nameID]
        rec.string=title.encode(rec.getEncoding())
cf=t['CFF '].cff
cf.fontNames[0]='Shangyuan-Regular'
cf.topDictIndex[0].FamilyName='Shangyuan'
cf.topDictIndex[0].FullName='Shangyuan Regular'
t.flavor='woff2'
t.save(out)
print(len(t.getBestCmap()),out.stat().st_size)
