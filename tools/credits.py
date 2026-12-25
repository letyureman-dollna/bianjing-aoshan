"""重建实际采用的素材清单。将原图、来源和改编版的对应关系写进数据目录。"""
from pathlib import Path
import json, hashlib
from fontTools.ttLib import TTFont
root=Path(__file__).resolve().parents[1]
catalog={}
data=root/'data/assets'
for id,key in [('rough_wood','roughwood'),('rusty_metal_03','patina'),('monastery_stone_floor','paving'),('lacquered_cherry_wood','timber'),('marble_cliff_02','mountain'),('crepe_satin','satin'),('carved_wooden_elephant','elephant'),('qwantani_dusk_1_puresky','sky')]:
    info=json.loads((data/(('sky' if key=='sky' else id)+'.json')).read_text())
    files=[]
    catalog[key]=dict(name=id,license='CC0-1.0',url='https://polyhaven.com/a/'+id,files=files)
    def add(file,src,output):
        b=(root/file).read_bytes()
        if 'md5' in src:assert hashlib.md5(b).hexdigest()==src['md5'],file
        files.append(dict(file=file,source=src['url'],use=output,bytes=len(b)))
    if key=='elephant':
        src=info['gltf']['1k']['gltf']
        add('art/library/'+id+'/'+src['url'].split('/')[-1],src,'WhiteElephant 四足着地点与步态参照')
        for name,child in src['include'].items():
            if name.endswith('.bin'):add('art/library/'+id+'/'+name,child,'WhiteElephant 四足着地点与步态参照')
    elif key=='sky':add('art/maps/sky.hdr',info['hdri']['2k']['hdr'],'public/textures/sky.hdr')
    else:
        for label,prop in [('color','Diffuse'),('normal','nor_gl'),('rough','Rough')]:
            src=info[prop]['2k' if key=='paving' else '1k']['jpg']
            add('art/maps/'+key+'-'+label+'.jpg',src,'public/textures/'+key+'-'+label+'.webp')
catalog['moon']={'name':'NASA Scientific Visualization Studio / CGI Moon Kit','url':'https://svs.gsfc.nasa.gov/4720/','license':'NASA media guidelines / NASA GSFC, Arizona State University','files':[{'source':'https://assets.science.nasa.gov/content/dam/science/cds/svs/a000000/a004700/a004720/lroc_color_2k.jpg','use':'public/textures/moon.jpg'}]}
catalog['silk']={'name':'上元灯录 · 仙人骑鹤、松鹤、宝相花与织锦','origin':'art/paint/纹样提示词.md','files':[{'source':'art/paint/silk.png','use':'public/textures/silk.webp'}]}
catalog['weaves']={'name':'上元灯录 · 梅枝、莲鲤、团窠和石榴锦','origin':'art/paint/纹样提示词.md','files':[{'source':'art/paint/weaves.png','use':'public/textures/weaves.webp'}]}
catalog['blossom']={'name':'上元灯录 · 梅鸟、蝶牡丹、双鱼和团花','origin':'art/paint/纹样提示词.md','files':[{'source':'art/paint/blossom.png','use':'public/textures/blossom.webp'}]}
catalog['kasaya']={'name':'上元灯录 · 缠枝、对鸟、花蔓、团花与金线起伏','origin':'tools/brocade.mjs','files':[{'source':'art/paint/kasaya.svg','use':'public/textures/kasaya.webp'},{'source':'tools/brocade.mjs','use':'public/textures/kasaya-normal.webp'}]}
catalog['gesso']={'name':'上元灯录 · 面部矿物敷色与细颗粒','origin':'tools/gesso.mjs','files':[{'source':'art/paint/gesso.png','use':'public/textures/gesso.webp'}]}
catalog['dragon']={'name':'上元灯录 · 青碧与石青鳞面、朱金火焰和铜黄虹膜','origin':'tools/dragon-ink.mjs','files':[{'source':'art/paint/dragon.png','use':'public/textures/dragon.webp'},{'source':'tools/dragon-ink.mjs','use':'public/textures/dragon-normal.webp'}]}
for key,label in [('fired','窑釉深浅、纹理与开片'),('loom','经纬组织、纤维和透光起伏')]:
    src=f'art/paint/{key}.png';dest=f'public/textures/{key}.webp'
    assert (root/src).stat().st_size>100000 and (root/dest).stat().st_size>10000
    catalog[key]={'name':'上元灯录 · '+label,'origin':'tools/craft-maps.mjs','files':[{'source':src,'use':dest}]}
catalog['lintels']={'name':'汴京鳌山 · 三门与宣和大牌','origin':'tools/sign-relief.py','license':'LXGW WenKai / SIL OFL 1.1，字形转为实体轮廓','files':[{'source':'art/paint/signs.svg','use':'art/paint/lintels.json'},{'source':'art/paint/lintels.json','use':'四块匾额，共 19 个浮雕金字'}]}
catalog['scales']={'name':'汴京鳌山 · 双龙鳞面底纹','origin':'tools/dragon-ground.mjs','files':[{'source':'art/paint/dragon-ground.png','use':'public/textures/dragon-ground.webp'}]}
(data/'used.json').write_text(json.dumps(catalog,ensure_ascii=False,indent=2))
license=root/'delivery/licenses'
license.mkdir(parents=True,exist_ok=True)
ofl=(data/'SourceHanSerif-license.txt').read_text()
ofl=ofl[ofl.index('This Font Software'):]
for font,tag in [('SourceHanSerifCN-Medium.otf','Shangyuan'),('LXGWWenKai-Regular.ttf','LXGWWenKai')]:
    file=Path.home()/'Library/Fonts'/font
    if not file.exists():continue
    copyright=TTFont(file)['name'].getDebugName(0)
    note=('\nShangyuan and YuandengBook are renamed subsets of Source Han Serif CN Medium. YuandengBook uses quadratic outlines. These modifications remain under OFL 1.1.\n' if tag=='Shangyuan' else '\nYuandengBrush is a renamed subset of LXGW WenKai Regular, licensed under OFL 1.1.\n')
    (license/(tag+'-OFL.txt')).write_text(copyright+'\n'+note+'\n'+ofl)
for path,name in [('three/LICENSE','ThreeJS-MIT'),('meshoptimizer/LICENSE.md','Meshoptimizer-MIT')]:
    src=(root/'node_modules'/path).read_text()
    if path.startswith('mesh'):src='Decoder 0.22\nCopyright (C) 2016-2024, by Arseny Kapoulkine (arseny.kapoulkine@gmail.com)\n\n'+src
    (license/(name+'.txt')).write_text(src)
print(len(catalog),'assets',len(list(license.glob('*.txt'))),'license files')
