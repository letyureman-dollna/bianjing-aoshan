"""将灯组发光密度转为世界坐标下的三维漫反射照明场。每一灯点均参与分层散射。"""
import numpy as np
from scipy.ndimage import gaussian_filter,zoom
import json,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]/'public/models'
o=np.array([-48,-2,-32])
shape=(96,64,104)
def bake(key):
    scene=json.loads((root/(key+'.json')).read_text())
    lamp=[(1.,.114,.025),(1.,.522,.158),(1.,.226,.038),(.068,.66,.76),(.762,.936,1),(.96,.22,.24)]
    dot=[(1,.248,.043),(1,.573,.181),(1,.086,.013),(.09,.59,.86),(.95,1,1),(.92,.228,.188)]
    sun=[(1,.219,.043),(1,.551,.192),(.13,.57,.95),(1,.086,.017)]
    lights=[]
    for x,y,z,r,t,i,*_ in scene['lamps']:
        lights.append([x,y,z,*[q*min(r*r,.82)*2.85 for q in lamp[i]]])
    for x,y,z,r,i,*tail in scene['points']:
        lights.append([x,y,z,*[q*r*r*.53 for q in dot[i]]])
    for x,y,z,i,l,r,vis in scene['lights']:
        lights.append([x,y,z,*[v*l*.0015 for v in sun[i]]])
    x=np.array(lights)
    f=np.zeros((*shape,3),np.float32)
    indices=np.round(x[:,:3]-o).astype(int)
    keep=np.all((indices>=0)&(indices<shape),axis=1)
    np.add.at(f,tuple(indices[keep].T),x[keep,3:])
    field=np.zeros_like(f)
    for sig,gain in [(.91,5.6),(2.23,6.4),(4.82,6.3),(9.8,4.51)]:
        field+=gaussian_filter(f,sigma=(sig,sig,sig,0),truncate=2.56)*gain
    y=(np.sqrt(np.clip(field,0,3)/3)*255+.5).astype(np.uint8)
    print(key,'peak',np.round(field.max(axis=(0,1,2)),3),'mean',round(field.mean(),4))
    rgb=y.transpose(2,1,0,3)
    (root/(key+'.irr')).write_bytes(rgb.tobytes())
for key in sys.argv[1:]:bake(key)

