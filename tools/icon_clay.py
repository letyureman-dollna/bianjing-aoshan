"""用有符号距离场融合掌骨、指节、象鼻及兽首。按零面交点的重心重建四边面，并轻度平滑。"""
import mesh as core
from mesh import *

class Clay:
    def __init__(self,step=.008):
        self.step=step;self.forms=[]
    def oval(self,c,d,soft=.03,axes=None):
        origin=np.array(c,float)
        if isinstance(d,(int,float)):d=(d,d,d)
        self.forms.append((origin,np.array(d,float),soft,None,np.array(axes,float) if axes is not None else np.eye(3)))
    def bone(self,a,b,r0,r1,soft=.026):
        self.forms.append((np.array(a,float),np.array(b,float),soft,r0,r1))
    def chain(self,pts,r,soft=.012,stride=1):
        indices=list(range(0,len(pts)-1,stride))+[len(pts)-1]
        def field(k,i):
            return k(i/(len(pts)-1)) if callable(k) else k
        for i,j in zip(indices,indices[1:]):
            self.bone(pts[i],pts[j],field(r,i),field(r,j),field(soft,i))
    def finish(self,mat,projection=None,rounds=2):
        step=self.step
        bounds=[]
        for x,y,soft,r,r2 in self.forms:
            if r is None:
                a=np.abs(r2.T)@y
                lo=x-a;hi=x+a
            else:
                lo=np.minimum(x-r,y-r2);hi=np.maximum(x+r,y+r2)
            margin=4*step+abs(soft)*1.4
            bounds.append((lo-margin,hi+margin))
        lo=np.min([b[0] for b in bounds],axis=0)
        hi=np.max([b[1] for b in bounds],axis=0)
        dims=np.ceil((hi-lo)/step).astype(int)+1
        lattice=np.full(dims,1.e4,np.float32)
        for (a,b,soft,r,r2),(p,q) in zip(self.forms,bounds):
            l=np.maximum(0,np.floor((p-lo)/step).astype(int))
            h=np.minimum(dims,np.ceil((q-lo)/step).astype(int)+1)
            span=tuple(slice(x,y) for x,y in zip(l,h))
            old=lattice[span]
            x,y,z=[(ix*step+lo[i]-a[i]).astype(np.float32) for i,ix in enumerate(np.ogrid[span])]
            if r is None:
                u,v,w=[(n[0]*x+n[1]*y+n[2]*z)/m for n,m in zip(r2,b)]
                d=(np.sqrt(u*u+v*v+w*w)-1.)*min(b)
            else:
                vec=b-a
                t=np.clip((x*vec[0]+y*vec[1]+z*vec[2])/max(1.e-10,vec@vec),0,1)
                d=np.sqrt((x-t*vec[0])**2+(y-t*vec[1])**2+(z-t*vec[2])**2)-(r+(r2-r)*t)
            if soft<0:old=-old
            if soft:
                h=np.maximum(0.,abs(soft)-np.abs(old-d))/abs(soft)
                new=np.minimum(old,d)-.25*abs(soft)*h*h
            else:new=np.minimum(old,d)
            lattice[span]=-new if soft<0 else new
        inside=lattice<0
        # 共享每条穿过零面的网格边，用四个相邻体素的代表点环绕边交点。
        stride=np.array([dims[1]*dims[2],dims[2],1])
        edges=[];f=lattice.ravel()
        for k in range(3):
            idx=np.stack(np.nonzero(np.diff(inside,axis=k)),axis=-1)
            if not len(idx):continue
            base=idx@stride;u=stride[(k+1)%3];v=stride[(k+2)%3]
            dist=idx.astype(float)
            dist[:,k]+=f[base]/(f[base]-f[base+stride[k]])
            quad=base[:,None]+np.array([-u-v,-v,0,-u])[None,:]
            flip=f[base]>=0
            quad[flip]=quad[flip,::-1]
            edges.append((dist,quad))
        points=np.concatenate([p for p,q in edges])
        voxels=np.concatenate([q for p,q in edges])
        _,codes,count=np.unique(voxels.ravel(),return_inverse=True,return_counts=True)
        codes=codes.ravel()
        mean=np.stack([np.bincount(codes,weights=t.repeat(4))/count for t in points.T],axis=-1)
        quads=codes.reshape(-1,4)
        neighbors=np.roll(quads,1,axis=1).ravel()
        for k in range(rounds):
            shift=np.stack([np.bincount(codes,weights=dim[neighbors])/count for dim in mean.T],axis=-1)
            mean+=.423*(shift-mean)
        coord=mean*step+lo
        start=verts(coord.tolist())
        uv=np.array([projection(p) for p in coord]) if projection else coord[:,[0,2]]
        uvs=uv[quads].tolist()
        for ids,t in zip((quads+start).tolist(),uvs):
            core.mesh.poly(ids,mat,t,True)
        return coord

