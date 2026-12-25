"""以成品工程为底片制作等距柱状全景。两端增加相同角度的余量，留给柔光和降噪。"""
from pathlib import Path
from math import pi
import bpy,sys,time,json,hashlib,struct
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/"tools"))
import pano_set,pano_panels
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def opt(k,v):
    return next((a.split('=',1)[1] for a in args if a.startswith(k+'=')),v)
draft='draft' in args
width=int(opt('w',2048 if draft else 12288))
samples=int(opt('samples',6 if draft else 112))
assert width%64==0
guard=width//32
panels=width>=9000 or "panels" in args
folder=opt('folder','sketch' if draft else 'render')
out=root/'data/qa/panorama'/folder
out.mkdir(parents=True,exist_ok=True)
positions={
  'street':('song',65,(-.316,-44.91,1.701),-.83),
  'water':('song',61,(-5.631,-18.109,1.69),-.852),
  'trough':('song',65,(.502,12.428,24.392),-.79),
}
select=opt('only',','.join(positions)).split(',')
assert all(n in positions for n in select)
def engine(s):
    c=s.cycles;r=s.render
    prefs=bpy.context.preferences.addons['cycles'].preferences
    try:
        if 'cpu' in args:raise ValueError('CPU selected')
        if sys.platform=='darwin':prefs.compute_device_type='METAL'
        prefs.refresh_devices()
        for d in prefs.devices:d.use=d.type==prefs.compute_device_type
        c.device='GPU' if any(d.use and d.type!='CPU' for d in prefs.devices) else 'CPU'
    except Exception:c.device='CPU'
    r.engine='CYCLES';r.resolution_x=width+guard*2;r.resolution_y=width//2
    r.pixel_aspect_x=1;r.pixel_aspect_y=1;r.resolution_percentage=100
    r.use_motion_blur=False;r.use_border=False;r.film_transparent=False
    r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB'
    r.image_settings.color_depth='8';r.image_settings.compression=15
    r.use_persistent_data=draft or panels
    c.samples=samples;c.use_adaptive_sampling=True
    c.adaptive_threshold=.07 if draft else .0195
    c.adaptive_min_samples=2 if draft else min(18,samples)
    c.use_denoising=True;c.max_bounces=7;c.diffuse_bounces=3
    c.glossy_bounces=4;c.transmission_bounces=6;c.transparent_max_bounces=6
    c.volume_bounces=0 if draft else 1
    c.sample_clamp_direct=21;c.sample_clamp_indirect=4
    c.use_auto_tile=not draft and not panels
    if not draft:c.tile_size=2048
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    if 'cpu' in args:r.threads_mode='FIXED';r.threads=int(opt('jobs',6))
    print('ENGINE',c.device,r.resolution_x,r.resolution_y,c.samples,flush=True)
def setup(s):
    d=bpy.data.cameras.new('观灯人')
    d.type='PANO';d.panorama_type='EQUIRECTANGULAR'
    d.clip_start=.015;d.clip_end=365;d.dof.use_dof=False
    edge=pi*(1+2*guard/width)
    d.longitude_min=-edge;d.longitude_max=edge
    d.latitude_min=-pi/2;d.latitude_max=pi/2
    assert abs(d.longitude_max-edge)<.000001 and abs(d.longitude_min+edge)<.000001
    cam=bpy.data.objects.new('观灯人',d);s.collection.objects.link(cam)
    cam.rotation_euler=(pi/2,0,0)
    s.camera=cam
    for obj in s.objects:
        if obj.name in ['Stars','Embers','NightMoon']:obj.hide_render=False
    return cam
def digest(path):
    with open(path,'rb') as f:return hashlib.sha256(f.read()).hexdigest()
def valid(path):
    if not path.exists() or path.stat().st_size<8192:return False
    with path.open('rb') as fi:
        b=fi.read(24);fi.seek(-12,2)
        return b[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',b[16:])==(width+guard*2,width//2) and b'IEND' in fi.read()
for key in ['song']:
    task=[n for n in select if positions[n][0]==key]
    if not task:continue
    project=root/'delivery'/f'{key}.blend'
    bpy.ops.wm.open_mainfile(filepath=str(project),use_scripts=False)
    scene=bpy.context.scene
    assert not any(i.source=='FILE' and not i.packed_file for i in bpy.data.images)
    engine(scene);cam=setup(scene);signature=digest(project)
    update=pano_set.install(scene,key)
    for name in task:
        _,frame,loc,ev=positions[name]
        scene.frame_set(frame);cam.location=loc
        if update:update(frame)
        scene.view_settings.exposure=ev+float(opt('ev',0))
        path=out/(name+'.png');record=out/(name+'.json')
        meta=dict(id=name,project=key,base=signature,setsha=digest(root/"tools/pano_set.py"),frame=frame,location=list(loc),ev=scene.view_settings.exposure,width=width,guard=guard,samples=samples,renderer=bpy.app.version_string)
        if panels:meta['panelsha']=pano_panels.digest(root/'tools/pano_panels.py')
        if valid(path) and record.exists():
            prev=json.loads(record.read_text())
            if all(prev.get(k)==v for k,v in meta.items()) and prev.get('sha256')==digest(path):
                print('SKIP',name,flush=True);continue
        print('VIEW',name,frame,loc,ev,flush=True)
        start=time.monotonic()
        scene.render.filepath=str(path)
        if panels:
            meta['panels']=pano_panels.capture(scene,cam,path,meta,bpy.ops.render.render)
        else:
            bpy.ops.render.render(write_still=True)
        assert valid(path)
        meta.update(seconds=round(time.monotonic()-start,2),sha256=digest(path))
        record.write_text(json.dumps(meta,ensure_ascii=False,indent=2))
        print('CAPTURE',name,meta['seconds'],path.stat().st_size,flush=True)

