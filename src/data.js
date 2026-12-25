import * as T from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js'
import {HDRLoader} from 'three/addons/loaders/HDRLoader.js'

const gl=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder)
const textures=new T.TextureLoader()
const cache=new Map()
export const url=path=>window.__files?.[path]||'./'+path
export const resource=(key,fn)=>{
  if(!cache.has(key))cache.set(key,fn().catch(error=>{cache.delete(key);throw error}))
  return cache.get(key)
}
export const bytes=async path=>{
  const r=await fetch(url(path))
  if(!r.ok)throw new Error(path+' · '+r.status)
  return r.arrayBuffer()
}
export const json=async path=>resource(path,async()=>JSON.parse(new TextDecoder().decode(await bytes(path))))
export const asset=name=>resource('glb-'+name,async()=>{
  const f=await gl.parseAsync(await bytes('models/'+name+'.glb'),'')
  f.scene.updateMatrixWorld(true)
  return f.scene
})
export const tex=(name,color=false,repeat=false)=>{
  const key=name.includes('.')?name:name+'.webp'
  return resource(key,async()=>{
    const t=await textures.loadAsync(url('textures/'+key))
    t.colorSpace=color?T.SRGBColorSpace:T.NoColorSpace
    if(repeat)t.wrapS=t.wrapT=T.RepeatWrapping
    t.anisotropy=4
    return t
  })
}
export const hdr=()=>resource('sky',()=>new HDRLoader().loadAsync(url('textures/sky.hdr')).then(x=>{x.mapping=T.EquirectangularReflectionMapping;return x}))
export const volume=name=>resource('irr-'+name,async()=>{
  const encoded=new Uint8Array(await bytes('models/'+name+'.irr'))
  const l=encoded.length/3
  if(l!==96*64*104)throw Error('光照场尺寸错误')
  const rgba=new Uint8Array(l*4)
  for(let i=0;i<l;i++){
    rgba[4*i]=encoded[3*i];rgba[4*i+1]=encoded[3*i+1];rgba[4*i+2]=encoded[3*i+2]
    rgba[4*i+3]=255
  }
  const f=new T.Data3DTexture(rgba,96,64,104)
  f.minFilter=f.magFilter=T.LinearFilter
  f.unpackAlignment=1;f.needsUpdate=true
  return f
})
export async function loadMaps(){
  const maps={}
  await Promise.all(['mountain','satin','timber','paving','roughwood','patina'].flatMap(k=>['color','normal','rough'].map(async m=>{
    maps[k+m]=await tex(k+'-'+m,m==='color',true)
  })))
  maps.blossom=await tex('blossom',true)
  maps.silk=await tex('silk',true)
  maps.weaves=await tex('weaves',true)
  ;[maps.gesso,maps.kasaya]=await Promise.all(['gesso','kasaya'].map(k=>tex(k,true)))
  ;[maps.dragon,maps.dragonNormal,maps.kasayaNormal]=await Promise.all([tex('dragon',true),tex('dragon-normal'),tex('kasaya-normal')])
  ;[maps.loom,maps.fired]=await Promise.all(['loom','fired'].map(name=>tex(name,false,true)))
  maps.loom.anisotropy=8
  maps.groundPigment=await tex('dragon-ground',false,true)
  maps.dragon.anisotropy=maps.dragonNormal.anisotropy=8
  maps.kasaya.anisotropy=maps.kasayaNormal.anisotropy=8
  for(const t of Object.values(maps)){
    t.flipY=false
    t.needsUpdate=true
  }
  return maps
}
export const bundle=key=>Promise.all([asset(key),json('models/'+key+'.json'),volume(key)])
export const vector=xyz=>new T.Vector3().fromArray(xyz)
export const common=()=>({
  chapter:{value:0},direction:{value:0},clock:{value:0},power:{value:1},phase:{value:1.2},field:{value:null},
  cityField:{value:null},loom:{value:null},fired:{value:null},paintedPaper:{value:null},brocade:{value:null},basinContacts:{value:Array.from({length:10},()=>new T.Vector3())},density:{value:1},resolution:{value:new T.Vector2(1600,900)},
})

