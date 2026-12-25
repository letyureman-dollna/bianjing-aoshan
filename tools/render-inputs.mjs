// 汇总真正进入离屏绘制的模型、数据图、着色器和镜头。封面与排版不参与三维取样。
import {createHash} from 'node:crypto'
import {readdir,readFile} from 'node:fs/promises'
import {fileURLToPath} from 'node:url'
import {resolve} from 'node:path'

const root=fileURLToPath(new URL('../',import.meta.url))
export async function renderInputs(scripts=[]){
  const files=['package-lock.json','data/qa/native/package-lock.json','tools/render-inputs.mjs','tools/gpu-check.mjs',
    'index.html','art/cinema/closeups.json','art/cinema/craft.json','art/cinema/lightcups.json',...scripts]
  for(const dir of ['src','public/fonts','public/models','public/textures']){
    const walk=async base=>{
      for(const q of await readdir(resolve(root,base),{withFileTypes:true})){
        if(q.name.startsWith('.'))continue
        if(q.isDirectory())await walk(base+'/'+q.name)
        if(q.isFile())files.push(base+'/'+q.name)
      }
    }
    await walk(dir)
  }
  const hash=createHash('sha256')
  for(const file of Array.from(new Set(files)).sort()){
    hash.update(file+'\0')
    hash.update(createHash('sha256').update(await readFile(resolve(root,file))).digest())
  }
  return hash.digest('hex')
}
if(process.argv[1]&&resolve(process.argv[1])===fileURLToPath(import.meta.url))console.log(await renderInputs(process.argv.slice(2)))
