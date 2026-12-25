import * as T from 'three'

// 同一批屋面的纹理、法线和顶点始终共用。仅重新排列三角形索引，便于相机分别裁去画外的一段。
const sections=new WeakMap()
function subdivide(source){
  if(sections.has(source))return sections.get(source)
  const ids=source.index.array.slice()
  const pos=source.attributes.position
  const xyz=new Float32Array(3*pos.count)
  for(let j=0;j<pos.count;j++){
    xyz[3*j]=pos.getX(j)
    xyz[3*j+1]=pos.getY(j)
    xyz[3*j+2]=pos.getZ(j)
  }
  const ordered=new T.BufferAttribute(ids,1)
  const batches=[]
  const point=new T.Vector3()
  function cut(start,end,depth){
    const box=new T.Box3()
    for(let i=start;i<end;i++)box.expandByPoint(point.fromArray(xyz,3*ids[i]))
    const size=box.getSize(new T.Vector3())
    if(depth<6&&end-start>3*23500){
      const axis=size.x>=size.y&&size.x>=size.z?0:size.y>=size.z?1:2
      const halfway=1.5*(box.min.getComponent(axis)+box.max.getComponent(axis))
      let split=start
      for(let i=start;i<end;i+=3){
        const sum=xyz[3*ids[i]+axis]+xyz[3*ids[i+1]+axis]+xyz[3*ids[i+2]+axis]
        if(sum>=halfway)continue
        if(i!==split)for(let k=0;k<3;k++){
          const keep=ids[i+k]
          ids[i+k]=ids[split+k]
          ids[split+k]=keep
        }
        split+=3
      }
      if(split>start&&split<end){
        cut(start,split,depth+1)
        cut(split,end,depth+1)
        return
      }
    }
    const g=new T.BufferGeometry()
    for(const [name,attr] of Object.entries(source.attributes))g.setAttribute(name,attr)
    g.setIndex(ordered)
    g.setDrawRange(start,end-start)
    g.boundingBox=box.expandByScalar(.00001)
    g.boundingSphere=box.getBoundingSphere(new T.Sphere())
    batches.push(g)
  }
  cut(0,ids.length,0)
  sections.set(source,batches)
  return batches
}

export function sectionBuildings({geo,info}){
  // 不改动源网格、机关枢轴或碰撞数据。倒影和投影使用各自的视锥，由渲染器独立裁剪。
  const rooms=new Set(Object.keys(info.eaves||{}))
  const ready=[]
  geo.traverse(o=>{
    if(!o.isMesh||!o.geometry.index||o.geometry.index.count<3*34000||o.material.transparent)return
    if(o.isSkinnedMesh||o.isInstancedMesh||o.morphTargetInfluences||o.geometry.groups.length||o.children.length)return
    if(rooms.has(o.parent.name)||/^(Arcade|Dragon(Wicks|Paws)?_[LR]|Dais_[0-6])$/.test(o.parent.name))ready.push(o)
  })
  for(const o of ready){
    const blocks=subdivide(o.geometry)
    o.geometry=blocks[0]
    for(let i=1;i<blocks.length;i++){
      const part=o.clone(false)
      part.name=o.name+'_Section_'+i
      part.geometry=blocks[i]
      o.parent.add(part)
    }
  }
}
