// 坐标、模型和碰撞图必须出自相同版本。连通性和余量在窗体帧率之外单独检验。
import {readFile} from 'node:fs/promises'
import {createHash} from 'node:crypto'
import {strict as assert} from 'node:assert'
import {street,stops,eyeLevel} from '../src/footpaths.js'
import grid from '../src/street-map.json' with {type:'json'}
export async function checkGround(){
  const files=Object.keys(grid.hashes)
  for(const path of files){
    const bytes=await readFile('public/models/'+path)
    assert.equal(createHash('sha256').update(bytes).digest('hex'),grid.hashes[path],path+' 更新后请执行 node tools/walk-map.mjs')
  }
  const info={maps:files.length,eyeLevel,paths:0,margin:1,stations:0,travels:0,pathsChecked:0,manualMoves:0,manualMargin:1}
  let seed=331805
  const random=()=>{seed=(1664525*seed+1013904223)>>>0;return seed/4294967296}
  for(const [id,list] of Object.entries(stops)){
    const field=street(id)
    for(const start of list){
      info.stations++
      assert(field.distance(start[1],start[2])>.78,id+start[0]+' 距灯架或游人过近')
      for(const end of list){
        if(start===end)continue
        const path=field.route(start[1],start[2],end[1],end[2])
        assert(path&&path.length>=2,id+start[0]+' → '+end[0]+' 无通路')
        assert.deepEqual(path[0],start.slice(1,3))
        assert.deepEqual(path.at(-1),end.slice(1,3))
        info.paths++
        for(let i=1;i<path.length;i++){
          const [x,z]=path[i-1],dx=path[i][0]-x,dz=path[i][1]-z
          const length=Math.hypot(dx,dz)
          info.travels+=length
          const samples=Math.ceil(length/.015)
          for(let step=1;step<=samples;step++){
            const gap=field.distance(x+dx*step/samples,z+dz*step/samples)
            assert(gap>=field.margin-1e-4)
            info.margin=Math.min(gap,info.margin)
            info.pathsChecked++
          }
        }
      }
      let [,x,z]=start
      for(let lap=0;lap<154;lap++){
        const a=2*Math.PI*random(),v=.2+.29*random()
        for(let step=0;step<14;step++){
          const [nextX,nextZ]=field.slide(x,z,v*Math.sin(a),v*Math.cos(a))
          assert(Math.hypot(nextX-x,nextZ-z)<v*1.05)
          x=nextX;z=nextZ
          assert(field.can(x,z))
          info.manualMargin=Math.min(info.manualMargin,field.distance(x,z))
          info.manualMoves++
        }
      }
    }
  }
  assert.deepEqual(Object.keys(stops),['song'])
  assert.equal(info.stations,6)
  assert.equal(info.paths,info.stations*(info.stations-1))
  assert(info.travels>1000&&info.pathsChecked>=Math.ceil(info.travels/.015))
  return info
}
