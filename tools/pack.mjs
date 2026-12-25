import {relief} from './relief.mjs'
import {NodeIO} from '@gltf-transform/core'
import {ALL_EXTENSIONS} from '@gltf-transform/extensions'
import {dedup,prune,meshopt} from '@gltf-transform/functions'
import {MeshoptEncoder,MeshoptDecoder} from 'meshoptimizer'
import fs from 'node:fs/promises'
await Promise.all([MeshoptEncoder.ready,MeshoptDecoder.ready])
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.encoder':MeshoptEncoder,'meshopt.decoder':MeshoptDecoder})
for(let name of process.argv.slice(2)){
 let src='data/assets/'+name+'.glb', dst='public/models/'+name+'.glb'
 let d=await io.read(src)
 await relief(d,name)
 const summary={name, meshes:d.getRoot().listMeshes().length, nodes:d.getRoot().listNodes().length,materials:d.getRoot().listMaterials().map(m=>m.getName()),tris:d.getRoot().listMeshes().reduce((n,m)=>n+m.listPrimitives().reduce((a,p)=>a+(p.getIndices()?.getCount()||0)/3,0),0)}
 await d.transform(dedup(),prune({keepAttributes:true,keepLeaves:true}),meshopt({encoder:MeshoptEncoder,level:'medium',quantizePosition:16,quantizeNormal:10,quantizeTexcoord:14}))
 await io.write(dst,d)
 const validation=await io.read(dst)
 summary.raw=(await fs.stat(src)).size
 summary.bytes=(await fs.stat(dst)).size
 summary.nodesOut=validation.getRoot().listNodes().length
 console.log(summary)
 await fs.writeFile('data/qa/'+name+'-geometry.json',JSON.stringify(summary,null,2))
}
