"""网页与离线工程共用局部镜头。网页采用 Y 轴朝上，Blender 采用 Z 轴朝上。"""
from pathlib import Path
from mathutils import Vector
from math import tan,radians
import bpy,json
root=Path(__file__).resolve().parents[1]
def bp(p):return Vector((p[0],-p[2],p[1]))
def specs():
    entries=json.loads((root/'art/cinema/closeups.json').read_text())
    assert len(set(e['id'] for e in entries))==len(entries)
    return entries
def label(e):
    return '细看 · '+(e['side']+' · ' if 'side' in e else '')+e['title']
def craft(name):
    return [e for e in json.loads((root/'art/cinema/craft.json').read_text()) if e['scene']==name]
def add(scene,name=None):
    entries=craft(name) if name else specs()
    if not entries:return
    group=bpy.data.collections.new('53 | 楼阁、灯彩与水工 · 近观' if name else '53 | 彩塑、双龙与百戏 · 近观')
    scene.collection.children.link(group)
    for e in entries:
        n=label(e)
        assert not scene.objects.get(n)
        c=bpy.data.cameras.new(n)
        c.clip_end=330;c.clip_start=.048
        c.lens=36/(2*tan(radians(e['fov'])/2)*16/9)
        c.dof.use_dof=True;c.dof.aperture_fstop=e.get('stop',2.22 if 'side' in e else 1.88)
        c.dof.focus_distance=(bp(e['look'])-bp(e['eye'])).length+e.get('shift',0)
        c.passepartout_alpha=1
        o=bpy.data.objects.new(n,c);group.objects.link(o)
        o.location=bp(e['eye'])
        o.rotation_euler=(bp(e['look'])-o.location).to_track_quat('-Z','Y').to_euler()
        o['画意']=e['caption'];o['观看帧']=e['frame'];o['网页定位']=e['id']
    return group
