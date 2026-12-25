// 锚点跟随真实三维关节。优先保留指定方向，在小屏与边缘处换边避开其他题签。
export function placeNotes(list){
  const w=innerWidth,h=innerHeight
  const portrait=w/h<1
  const compact=w<=820||portrait
  const top=compact&&h>580?121:h<580?55:76
  const bottom=h-(compact&&h>580?212:h<580?79:119)
  const rects=[]
  const step=compact?24:34
  const keepOut=document.getElementById('sideTools').getBoundingClientRect()
  const busy=document.querySelector('.interact').getBoundingClientRect()
  for(const r of [keepOut,busy])if(r.width>0)rects.push(r)
  const hit=(a,b,g=6)=>a.left<b.right+g&&a.right+g>b.left&&a.top<b.bottom+g&&a.bottom+g>b.top
  const anchors=list.map(({x,y})=>({left:x-3,right:x+3,top:y-3,bottom:y+3}))
  for(const {marker,x,y,dx,dy,depth} of list){
    if(depth>1||depth< -1||x<7||x>w-7||y<top-12||y>bottom+36){
      marker.style.opacity='0';continue
    }
    const label=marker.lastElementChild
    const width=label.offsetWidth,height=label.offsetHeight
    let best=Infinity,match
    for(const side of [dx,-dx])for(const up of [dy,-dy]){
      for(const dist of [1,1.88,.18,2.74]){
        const px=x+side*step
        const left=Math.max(8,Math.min(w-width-8,px-(side<0?width:0)))
        const py=Math.max(top+height/2,Math.min(bottom-height/2,y+up*dist*step))
        const rect={left,right:left+width,top:py-height/2,bottom:py+height/2}
        const endX=Math.max(left,Math.min(left+width,x))
        const endY=Math.max(rect.top,Math.min(rect.bottom,y))
        const length=Math.hypot(x-endX,y-endY)
        const cost=(side===dx?0:7)+(up===dy?0:16)+Math.abs(dist-1)*12+Math.abs(px-(side<0?rect.right:left))*.92
          +anchors.filter(a=>hit(a,rect)).length*97+rects.filter(a=>hit(a,rect)).length*995+(length<14?320:0)
        if(cost<best){best=cost;match={rect,angle:Math.atan2(endY-y,endX-x),length}}
      }
    }
    const {angle,length,rect}=match
    rects.push(rect)
    marker.style.opacity=best>=990?'0':'1'
    marker.style.transform='translate3d('+x+'px,'+y+'px,0)'
    marker.style.setProperty('--length',length+'px')
    marker.style.setProperty('--angle',angle+'rad')
    label.style.transform='translate3d('+(rect.left-x)+'px,'+(rect.top-y)+'px,0)'
  }
}
