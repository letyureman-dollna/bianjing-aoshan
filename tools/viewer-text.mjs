// 按 JavaScript 语法去掉注释，保留模板、动态标题、回退文案和所有机位说明。
import {readFileSync,readdirSync} from 'node:fs'
import {resolve} from 'node:path'
import {fileURLToPath} from 'node:url'
import {transformSync} from 'esbuild'

const root=fileURLToPath(new URL('../',import.meta.url))
const raw=rel=>readFileSync(resolve(root,rel),'utf8')
export function viewerText(){
  const strings=['index.html','content/research/汴京鳌山考据.json','art/cinema/shots.json','art/cinema/closeups.json','art/cinema/craft.json'].map(raw)
  for(const key of readdirSync(resolve(root,'src')).sort()){
    if(!key.endsWith('.js'))continue
    strings.push(transformSync(raw('src/'+key),{charset:'utf8',legalComments:'none',loader:'js',sourcefile:key}).code)
  }
  return strings.join('\n')
}
if(process.argv[1]&&resolve(process.argv[1])===fileURLToPath(import.meta.url))process.stdout.write(viewerText())
