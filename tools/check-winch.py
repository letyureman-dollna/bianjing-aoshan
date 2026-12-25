"""用 Blender 部件网格检查提桶、拨叉、提梁和辘轳的循环运动。先运行 npm test。"""
import bpy,math,sys,itertools,json
import numpy as np
from mathutils.bvhtree import BVHTree
from pathlib import Path
root=Path(__file__).resolve().parents[1]
base=root/'data/qa/validation'
motion=json.loads((base/'hoist-path.json').read_text())
bpy.ops.wm.open_mainfile(filepath=str(root/'art/blender/song-parts.blend'),use_scripts=False)
parts=motion['parts']
fixed=['Skeleton','HoistBearings','Peaks']
all_parts=parts+fixed
groups=list(itertools.combinations(parts,2))+list(itertools.product(parts,fixed))
step=8 if 'draft' in sys.argv else 1
class Shape:
    def __init__(self,name):
        self.name=name
        o=bpy.data.objects[name]
        self.basis=tuple(o.location)+(0.,)
        mesh=o.data
        self.src=np.empty(len(mesh.vertices)*3,np.float32)
        mesh.vertices.foreach_get('co',self.src)
        self.src=self.src.reshape(-1,3)
        self.faces=[]
        self.material=[]
        for tri in mesh.loop_triangles:
            material=mesh.materials[tri.material_index].name
            if material=='water':continue
            self.faces.append(tuple(tri.vertices))
            self.material.append(material)
        self.faces=np.asarray(self.faces,dtype=np.int32)
        self.triangles=self.faces.tolist()
        self.matrix=()
        self.set(self.basis)
    def set(self,data):
        value=tuple(data)
        if value==self.matrix:return
        self.matrix=value
        x,y,z,w=self.matrix
        c,s=math.cos(w),math.sin(w)
        self.points=self.src@np.array(((1,0,0),(0,c,s),(0,-s,c)),np.float32)+np.array([x,y,z],np.float32)
        self.lower=self.points.min(axis=0)
        self.upper=self.points.max(axis=0)
        self._tree=None
    @property
    def tree(self):
        if self._tree is None:self._tree=BVHTree.FromPolygons(self.points.tolist(),self.triangles,all_triangles=True,epsilon=0)
        return self._tree
    def hits(self,other):
        if (self.upper<other.lower).any() or (self.lower>other.upper).any():return []
        return self.tree.overlap(other.tree)
shapes={key:Shape(key) for key in all_parts}
def allowed(a,b,i,j):
    # 以下仅排除实体轴与自身轴套、轴销与提梁底端的设计接合。
    key=(a.name,b.name)
    if key==('Bucket','Bail'):
        tri=b.points[b.faces[j]]-np.array(a.matrix[:3])
        return np.linalg.norm(tri[:,1:],axis=-1).min()<.086 and np.min(np.abs(tri[:,0]))>.595
    if key==('BucketFork','HoistBearings'):
        tri=b.points[b.faces[j]]-np.array(a.matrix[:3])
        return np.min(tri[:,0])>1.31 and np.max(np.abs(tri[:,1]))<.214 and np.min(np.abs(tri[:,2]))<.19
    if key==('Windlass','Skeleton'):
        tri=a.points[a.faces[i]]-np.array(a.matrix[:3])
        return a.material[i]=='gold' and np.max(np.linalg.norm(tri[:,1:],axis=1))<.154 and np.max(np.abs(tri[:,0]))>2.28
    return False
report={'method':'源部件三角网格相交，剔除水体和三组设计接合。使用离散运动取样，未检查材料厚度、承载、摩擦或实体可行性。','parts':{k:len(v.faces) for k,v in shapes.items()},'samples':0,'groups':{},'issues':[]}
for x,y in groups:report['groups'][x+'/'+y]={'checked':0,'joint':0,'outside':0}
prev={}
for frame in motion['track'][::step]:
    for name,data in zip(parts,frame['parts']):shapes[name].set(data)
    for x,y in groups:
        a,b=shapes[x],shapes[y]
        event=report['groups'][x+'/'+y]
        state=(a.matrix,b.matrix)
        if prev.get((x,y))==state:continue
        prev[(x,y)]=state
        impacts=a.hits(b)
        event['checked']+=1
        unexpected=[(i,j) for i,j in impacts if not allowed(a,b,i,j)]
        if len(impacts)>len(unexpected):event['joint']+=1
        if unexpected:
            event['outside']+=1
            if event['outside'] in [1,2,8,12,24,48,100,250,500]:
                i,j=unexpected[len(unexpected)//2]
                case={'time':round(frame['t'],5),'group':x+'/'+y,'pairs':len(unexpected),'mesh':[a.material[i],b.material[j]],'a':a.points[a.faces[i]].mean(axis=0).round(4).astype(float).tolist(),'b':b.points[b.faces[j]].mean(axis=0).round(4).astype(float).tolist(),'faces':[int(i),int(j)]}
                report['issues'].append(case)
                print('OVERLAP',case['time'],x,y,len(unexpected),case['mesh'],[round(p,3) for p in case['a']],[round(p,3) for p in case['b']],flush=True)
    report['samples']+=1
report['unplanned']=sum(x['outside'] for x in report['groups'].values())
dest=base/('hoist-stack-preview.json' if step!=1 else 'hoist-stack.json')
dest.write_text(json.dumps(report,indent=2,ensure_ascii=False))
print('MESH TEST',report['samples'],report['unplanned'],flush=True)
assert report['unplanned']==0,'检查列出的部件接触'

