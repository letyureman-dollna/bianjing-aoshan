import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import mesh as core
args=sys.argv[sys.argv.index('--')+1:]
for name in args:
    print("BEGIN:",name,flush=True)
    core.init({'song':248,'city':163,'kit':21}[name])
    if name=='kit':
        from figures import prototypes
        prototypes()
    elif name=='city':
        from city import street
        street()
    else:
        module=__import__(name)
        module.build()
    core.export(name)
    core.bind()
    core.bpy.context.scene.world=core.bpy.data.worlds.new('Moonlight')
    core.bpy.ops.wm.save_as_mainfile(filepath=str(core.BUILD/(name+'-parts.blend')),compress=True)
    print("FINISHED:",name,flush=True)
