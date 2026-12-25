"""按原始灯光和色彩管理渲染汴京工程。可对旧、新工程在同一镜头和帧号下重新采样。"""
from pathlib import Path
import bpy,sys,time,json,hashlib,math
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'tools'))
from icon_lenses import specs,label,add
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def val(k,v):return next((e.split('=',1)[1] for e in args if e.startswith(k+'=')),v)
draft='draft' in args
previous='previous' in args
out=root/'data/qa/icon-review'/val('folder','blender-pilot' if draft else 'before' if previous else 'after')
out.mkdir(parents=True,exist_ok=True)
home=root/('data/qa/icon-review/prior/delivery' if previous else 'data/qa/validation/staged' if 'staged' in args else 'delivery')
file=home/'song.blend'
bpy.ops.wm.open_mainfile(filepath=str(file),use_scripts=False)
s=bpy.context.scene;c=s.cycles;r=s.render
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
base=digest(file)
if not s.objects.get(label(specs()[0])):add(s)
prefs=bpy.context.preferences.addons['cycles'].preferences
try:
    if sys.platform=='darwin':prefs.compute_device_type='METAL'
    prefs.refresh_devices()
    for d in prefs.devices:d.use=d.type==prefs.compute_device_type
    c.device='GPU' if any(d.use and d.type!='CPU' for d in prefs.devices) and 'cpu' not in args else 'CPU'
except Exception:c.device='CPU'
print('ENGINE',s.render.engine,c.device,'SOURCE',file,flush=True)
r.resolution_x=int(val('w',1200 if draft else 3840))
r.resolution_y=r.resolution_x*9//16
r.resolution_percentage=100
r.image_settings.compression=19
r.image_settings.color_depth='8'
r.use_persistent_data=True
if 'cpu' in args:r.threads_mode='FIXED';r.threads=int(val('threads','7'))
r.use_motion_blur=False
c.samples=int(val('samples',8 if draft else 112))
c.use_adaptive_sampling=True
c.adaptive_threshold=.076 if draft else .018
c.use_denoising=True
s.view_settings.exposure=float(val('ev',-.88))
wide='正观,御街,侧望,龙首,文殊,普贤,纸人'.split(',')
shots=[(n,n,1) for n in wide]+[(a['id'],label(a),a['frame']) for a in specs()]
wanted=val('only',','.join(a[0] for a in shots)).split(',')
assert all(n in [a[0] for a in shots] for n in wanted)
for id,tag,f in shots:
    if id not in wanted:continue
    s.camera=cam=s.objects[tag]
    s.frame_set(int(val('frame',f)))
    r.filepath=str(out/(id+'.png'))
    target=Path(r.filepath);stamp=target.with_suffix('.json')
    settings={'project':base,'name':tag,'id':id,'samples':c.samples,'w':r.resolution_x,'h':r.resolution_y,'exposure':s.view_settings.exposure,'frame':s.frame_current,'transform':list(cam.location)+list(cam.rotation_euler),'lens':cam.data.lens,'focus':cam.data.dof.focus_distance,'fstop':cam.data.dof.aperture_fstop,'view':s.view_settings.view_transform,'look':s.view_settings.look}
    if target.exists() and stamp.exists() and 'force' not in args:
        finished=json.loads(stamp.read_text())
        if finished['settings']==settings and digest(target)==finished['digest']:
            print('SKIP',id,flush=True);continue
    print('SHOT',id,tag,s.frame_current,flush=True)
    start=time.monotonic()
    bpy.ops.render.render(write_still=True)
    record={'settings':settings,'digest':digest(target),'duration':round(time.monotonic()-start,2)}
    stamp.write_text(json.dumps(record,ensure_ascii=False,indent=2))
    print('DONE',id,record['duration'],target.stat().st_size,flush=True)

