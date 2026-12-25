"""从汴京鳌山工程的相机取景，按源工程、镜头和采样校验续拍。"""
import bpy,sys,hashlib,json,time
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'tools'))
from icon_lenses import craft,label
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def val(k,d):return next((s.split('=',1)[1] for s in args if s.startswith(k+'=')),d)
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
def out(*msg):print(*msg,flush=True)
draft='draft' in args
qa=root/'data/qa/craft'
dest=qa/val('folder','survey' if draft else 'plates')
dest.mkdir(exist_ok=True,parents=True)
catalog={'song':[('辘轳',42),('桶口',65)]}
scenes=val('scene',','.join(catalog)).split(',')
include=val('only','').split(',') if val('only','') else []
for name in scenes:
    file=root/('data/qa/validation/staged' if 'staged' in args else 'delivery')/(name+'.blend')
    shots=[]
    if 'wide' not in args:
        shots.extend((p['id'],label(p),p['frame'],p.get('blenderEv')) for p in craft(name))
    if 'detail' not in args:
        shots.extend((name+'-'+n,n,f,(v[0] if v else None)) for n,f,*v in catalog[name])
    if include:shots=[q for q in shots if q[0] in include]
    if not shots:continue
    bpy.ops.wm.open_mainfile(filepath=str(file),use_scripts=False)
    scene=bpy.context.scene;engine=scene.cycles;r=scene.render
    base=sha(file)
    try:
        pref=bpy.context.preferences.addons['cycles'].preferences
        if sys.platform=='darwin':pref.compute_device_type='METAL'
        pref.refresh_devices()
        for dev in pref.devices:dev.use=dev.type==pref.compute_device_type
        engine.device='GPU' if any(d.use and d.type!='CPU' for d in pref.devices) and 'cpu' not in args else 'CPU'
    except Exception:engine.device='CPU'
    if engine.device=='CPU':r.threads_mode='FIXED';r.threads=int(val('threads',6))
    r.resolution_x=int(val('w',960 if draft else 3840));r.resolution_y=round(r.resolution_x*9/16)
    r.resolution_percentage=100;r.use_persistent_data=True;r.use_motion_blur=False
    r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB'
    r.image_settings.color_depth='8';r.image_settings.compression=21
    engine.samples=int(val('samples',8 if draft else 112))
    engine.use_adaptive_sampling=True;engine.use_denoising=True
    engine.adaptive_threshold=float(val('threshold',.078 if draft else .018))
    ev=scene.view_settings.exposure
    out('SOURCE',file.name,base,engine.device,len(shots))
    for key,title,frame,exposure in shots:
        path=dest/(key+'.png');info=path.with_suffix('.json')
        cam=scene.objects[title]
        scene.frame_set(frame)
        scene.camera=cam
        scene.view_settings.exposure=float(val('ev',ev if exposure is None else exposure))
        settings=dict(scene=name,project=base,id=key,name=title,frame=frame,
            samples=engine.samples,threshold=round(engine.adaptive_threshold,6),w=r.resolution_x,h=r.resolution_y,
            exposure=scene.view_settings.exposure,transform=list(cam.location)+list(cam.rotation_euler),
            lens=cam.data.lens,focus=cam.data.dof.focus_distance,fstop=cam.data.dof.aperture_fstop,
            view=scene.view_settings.view_transform,look=scene.view_settings.look)
        if path.exists() and info.exists() and 'force' not in args:
            record=json.loads(info.read_text())
            if settings==record['settings'] and record['digest']==sha(path):
                out('SKIP',key);continue
        r.filepath=str(path)
        out('START',key,title,frame)
        start=time.monotonic()
        bpy.ops.render.render(write_still=True)
        record={'settings':settings,'duration':round(time.monotonic()-start,2),'digest':sha(path)}
        info.write_text(json.dumps(record,ensure_ascii=False,indent=2))
        out('DONE',key,record['duration'],path.stat().st_size)
    r.use_persistent_data=False
