"""从打包好的汴京工程出四幅机关近景。使用原工程相机与场景灯光，逐镜设定曝光。"""
from pathlib import Path
import bpy,sys,time,json,hashlib
root=Path(__file__).resolve().parents[1]
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def opt(k,v):
    return next((arg.split('=',1)[1] for arg in args if arg.startswith(k+'=')),v)
draft='draft' in args
folder=opt('folder','hoist-draft' if draft else 'hoist-stills')
out=root/'data/qa/validation'/folder
out.mkdir(exist_ok=True,parents=True)
original=root/'delivery/song.blend'
def digest(path):return hashlib.file_digest(path.open('rb'),'sha256').hexdigest()
project=digest(original)
bpy.ops.wm.open_mainfile(filepath=str(original),use_scripts=False)
s=bpy.context.scene
r=s.render
prefs=bpy.context.preferences.addons['cycles'].preferences
try:
    if sys.platform=='darwin':prefs.compute_device_type='METAL'
    prefs.refresh_devices()
    for d in prefs.devices:d.use=d.type==prefs.compute_device_type
    s.cycles.device='GPU' if any(d.use and d.type!='CPU' for d in prefs.devices) else 'CPU'
except Exception:s.cycles.device='CPU'
print('CYCLES',s.cycles.device,flush=True)
r.resolution_x=int(opt('w',960 if draft else 3840))
r.resolution_y=r.resolution_x*9//16
r.resolution_percentage=100
r.image_settings.compression=18
r.use_persistent_data=True
s.cycles.samples=int(opt('samples',6 if draft else 112))
s.cycles.use_adaptive_sampling=True
s.cycles.adaptive_threshold=.076 if draft else .019
s.cycles.use_denoising=True
s.cycles.max_bounces=7
s.cycles.diffuse_bounces=3
s.cycles.glossy_bounces=4
s.cycles.transmission_bounces=6
r.use_motion_blur=False
shots=[('拨叉',58,-.83),('木柜',int(opt('tank',85)),-.81),('桶口',int(opt('cup',65)),-.92),('辘轳',42,-.87)]
records=[]
for name,f,ev in shots:
    if name not in opt('only','拨叉,木柜,桶口,辘轳').split(','):continue
    s.camera=cam=s.objects[name]
    s.frame_set(f)
    s.view_settings.exposure=ev+float(opt('delta',0))
    save=out/('song-'+name+'.png')
    r.filepath=str(save)
    print('SHOT',name,f,ev,cam.location[:],cam.data.lens,flush=True)
    meta={'camera':name,'frame':f,'exposure':s.view_settings.exposure,'location':list(cam.location),'lens':cam.data.lens,'samples':s.cycles.samples,'file':save.name,'project':project,'width':r.resolution_x,'height':r.resolution_y,'threshold':s.cycles.adaptive_threshold}
    stamp=save.with_suffix('.json')
    if not (save.is_file() and stamp.is_file() and 'force' not in args and json.loads(stamp.read_text())==dict(meta,sha256=digest(save))):
        sys.path.insert(0,str(root/'tools'))
        from film_io import retire
        retire(save);retire(stamp)
        start=time.monotonic()
        bpy.ops.render.render(write_still=True)
        print('DONE',name,round(time.monotonic()-start,1),save.stat().st_size,flush=True)
        stamp.write_text(json.dumps(dict(meta,sha256=digest(save)),ensure_ascii=False,indent=2))
    records.append(json.loads(stamp.read_text()))
(out/'views.json').write_text(json.dumps(records,ensure_ascii=False,indent=2))

