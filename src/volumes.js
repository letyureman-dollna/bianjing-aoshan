import * as T from 'three'

// 物件多为不对称的悬挂物，挂点与球心相隔较远。三种檐件、四种灯形精度共用最大包围盒。
export function boundMembers(layers,items,motion=0){
  const box=new T.Box3()
  for(const {geometry:g} of layers){
    if(!g.boundingBox)g.computeBoundingBox()
    box.union(g.boundingBox)
  }
  const ready=box.getBoundingSphere(new T.Sphere())
  for(const item of items){
    item.bounds=ready.clone().applyMatrix4(item.matrix)
    item.bounds.radius=(item.bounds.radius+motion*item.matrix.getMaxScaleOnAxis())*1.039+.002
  }
}

// 地面和水面都可能映出正画幅外的灯。对水平面镜像后的包围球再做一次视锥测试。
export function viewVolumes(){
  const projection=new T.Matrix4(),frustum=new T.Frustum(),other=new T.Sphere()
  const levels=[]
  const clip={
    key:'',
    prepare(cam,floor,sheet){
      projection.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse)
      frustum.setFromProjectionMatrix(projection)
      levels.length=0
      if(floor.visible)levels.push(floor.position.y)
      if(sheet?.visible)levels.push(sheet.position.y)
      clip.key=levels.join(',')
      return clip
    },
    direct(sphere){return frustum.intersectsSphere(sphere)},
    reflected(sphere){
      for(const y of levels){
        if(sphere.center.y+sphere.radius<y)continue
        other.copy(sphere)
        other.center.y=2*y-other.center.y
        if(frustum.intersectsSphere(other))return true
      }
      return false
    }
  }
  return clip
}
