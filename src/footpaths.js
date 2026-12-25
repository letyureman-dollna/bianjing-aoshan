// 路径只使用内街的地面。模型坐标第二轴为高度。步行视点与镜头推拉相互独立。
import map from './street-map.json' with {type:'json'}
const {x0,z0,w,h,n}=map
const {max,min,round,hypot,sqrt,abs}=Math
const margin=.48
const fields=new Map()
export const eyeLevel=1.66
export const stops={
  song:[
    ['御街',0,48,0,17.7,1],
    ['青狮',-2.68,20.02,-7.59,4.33,10.67],
    ['白象',2.66,19.99,7.32,4.28,10.73],
    ['都门',0,11.57,0,6.74,2.32],
    ['龙下',15.99,9.53,8.28,12.61,5.61],
    ['山后',2.19,-23.94,0,6.93,-15.42]
  ]
}
export function street(id){
  if(!Object.hasOwn(stops,id))return null
  if(fields.has(id))return fields.get(id)
  const d=new Float32Array(w*h).fill(100)
  const block=lines=>{
    for(let i=0;i<lines.length;i+=2)d.fill(0,lines[i],lines[i]+lines[i+1])
  }
  block(map.parts.city);block(map.parts[id])
  for(let x=0;x<w;x++){d[x]=0;d[(h-1)*w+x]=0}
  for(let z=0;z<h;z++){d[z*w]=0;d[z*w+w-1]=0}
  // 沿两轴分别求至最近占用格的距离平方。只保留一米内的邻近物体。
  const temp=new Float32Array(h)
  for(let z=0;z<h;z++){
    let last=-100
    for(let x=0,k=z*w;x<w;x++,k++){
      if(!d[k])last=x
      d[k]=min(100,(x-last)**2)
    }
    last=w+100
    for(let x=w-1,k=z*w+w-1;x>=0;x--,k--){
      if(!d[k])last=x
      d[k]=min(d[k],(x-last)**2)
    }
  }
  for(let x=0;x<w;x++){
    for(let z=0;z<h;z++)temp[z]=d[z*w+x]
    for(let z=0;z<h;z++){
      let r=temp[z]
      const hi=min(h,z+10)
      for(let j=max(0,z-9);j<hi&&r>0;j++)r=min(r,temp[j]+(z-j)**2)
      d[z*w+x]=sqrt(r)/n
    }
  }
  function distance(x,z){
    const a=(x-x0)*n,b=(z-z0)*n
    if(a<=0||b<=0||a>=w-1||b>=h-1)return 0
    const i=a|0,j=b|0,p=a-i,q=b-j,k=w*j+i
    return (d[k]*(1-p)+d[k+1]*p)*(1-q)+(d[k+w]*(1-p)+d[k+w+1]*p)*q
  }
  const can=(x,z)=>distance(x,z)>=margin
  function slide(x,z,dx,dz){
    const steps=max(1,Math.ceil(hypot(dx,dz)/.036))
    dx/=steps;dz/=steps
    for(let i=0;i<steps;i++){
      if(can(x+dx,z+dz)){x+=dx;z+=dz;continue}
      const ex=x+dx,ez=z+dz
      const nx=distance(ex+.046,ez)-distance(ex-.046,ez),nz=distance(ex,ez+.046)-distance(ex,ez-.046)
      const n2=nx*nx+nz*nz
      if(n2<1e-8)break
      const proj=min(0,nx*dx+nz*dz)/n2
      const sx=dx-proj*nx,sz=dz-proj*nz
      if(can(x+sx,z+sz)){x+=sx;z+=sz;continue}
      const k=(margin+.001-distance(x+sx,z+sz))/sqrt(n2)
      if(k<=.018&&can(x+sx+k*nx,z+sz+k*nz)){x+=sx+k*nx;z+=sz+k*nz;continue}
      break
    }
    return [x,z]
  }
  // 先在 20 厘米的方格上寻找避开灯架与行人的路，再用连续的直线段消去阶梯折角。
  const center=k=>[x0+k%w/n,z0+Math.floor(k/w)/n]
  const gap=(x1,z1,x2,z2,r)=>{
    const dx=x2-x1,dz=z2-z1,ticks=Math.ceil(hypot(dx,dz)/.041)
    for(let i=1;i<=ticks;i++)if(distance(x1+dx*i/ticks,z1+dz*i/ticks)<r)return false
    return true
  }
  const link=(x,z)=>{
    let best=Infinity,idx=-1
    const i=round((x-x0)*n/2)*2,j=round((z-z0)*n/2)*2
    for(let b=max(0,j-6);b<=min(h-1,j+6);b+=2)for(let a=max(0,i-6);a<=min(w-1,i+6);a+=2){
      const k=b*w+a,r=d[k]
      if(r<.568)continue
      const u=x0+a/n,v=z0+b/n,score=(x-u)**2+(z-v)**2+.089*(1-r)
      if(score<best&&gap(x,z,u,v,margin-.0001)){idx=k;best=score}
    }
    return idx
  }
  function route(x,z,tx,tz){
    if(!can(x,z)||!can(tx,tz))return null
    if(gap(x,z,tx,tz,.73))return [[x,z],[tx,tz]]
    const start=link(x,z),goal=link(tx,tz)
    if(start<0||goal<0)return null
    const cost=new Float32Array(w*h).fill(Infinity),from=new Int32Array(w*h).fill(-1)
    const seen=new Uint8Array(w*h)
    const queue=[]
    function put(node,value){
      let i=queue.length
      while(i>0){
        const p=(i-1)>>1
        if(queue[p].value<=value)break
        queue[i]=queue[p];i=p
      }
      queue[i]={node,value}
    }
    function next(){
      const first=queue[0].node,last=queue.pop()
      if(!queue.length)return first
      let i=0
      while(i*2+1<queue.length){
        let c=i*2+1
        if(c+1<queue.length&&queue[c+1].value<queue[c].value)c++
        if(last.value<=queue[c].value)break
        queue[i]=queue[c];i=c
      }
      queue[i]=last
      return first
    }
    cost[start]=0;put(start,0)
    const [gx,gz]=center(goal)
    const offsets=[-1,1,-w,w,w-1,w+1,-w+1,-w-1]
    while(queue.length){
      const p=next()
      if(p===goal)break
      if(seen[p])continue
      seen[p]=1
      for(let j=0;j<offsets.length;j++){
        const o=offsets[j],v=p+o*2
        if(seen[v]||d[v]<.568||d[p+o]<.568)continue
        const c=cost[p]+(j<4?.2:.28284271)*(1+5.9*(1-d[v])**2)
        if(c>=cost[v])continue
        cost[v]=c;from[v]=p
        const dx=abs(x0+v%w/n-gx),dz=abs(z0+Math.floor(v/w)/n-gz)
        put(v,c+max(dx,dz)+.4142*min(dx,dz))
      }
    }
    if(!Number.isFinite(cost[goal]))return null
    const poly=[[tx,tz]]
    for(let k=goal;k>=0;k=from[k])poly.push(center(k))
    poly.push([x,z]);poly.reverse()
    const path=[poly[0]]
    for(let i=0;i<poly.length-1;){
      let b=i+1
      const aim=min(.79,distance(...poly[i])-.001)
      for(let j=i+2;j<poly.length;j++){
        if(!gap(...poly[i],...poly[j],max(.556,aim)))break
        b=j
      }
      if(!gap(...poly[i],...poly[b],margin-.0001))return null
      if(hypot(poly[i][0]-poly[b][0],poly[i][1]-poly[b][1])>.001)path.push(poly[b])
      i=b
    }
    return path
  }
  const api={distance,can,slide,route,margin}
  fields.set(id,api)
  return api
}
