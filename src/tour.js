// 以机关的观看顺序编排全卷。每段直接驱动场景，保留拖动接管和逐条查证。
const stop=(scene,view,seconds,caption,opts={})=>({scene,view,seconds,caption,...opts})
export const route=[
  stop('song',0,6.7,'北宋汴京，上元前后，旧城门一直开到天明。',{light:0,at:11.32,yaw:-.029}),
  stop('song',1,5.4,'灯山两侧，文殊、普贤的手会摇动，各从指间流出五道水。',{at:14.26,yaw:.067}),
  stop('song',5,6.13,'《东京梦华录》记下了山上的辘轳。水从低处绞上山尖。',{at:12.14,yaw:.031,bucket:true}),
  stop('song',9,4.27,'在这套推演里，桶侧短轴落进木托。',{at:1.427,rate:.35,yaw:-.066,zoom:.021}),
  stop('song',7,3.94,'拨叉带动桶身，水翻过桶沿。',{at:1.91,rate:.39,yaw:-.023,zoom:.067}),
  stop('song',8,4.06,'水沿槽入柜。孟元老写道，“用木柜贮之”。',{at:2.938,rate:.294,yaw:.061,zoom:.038}),
  stop('song',6,7.56,'水从高处放下。两道蓝线示意通往造像的水路。',{at:14.68,rate:.656,yaw:.163}),
  stop('song',2,5.32,'到普贤手中，水分作五道。山前望去，“如瀑布状”。',{at:15.7,rate:.71,yaw:-.078}),
  stop('song',3,4.7,'门上两条龙，里头是草把，外面罩着青幕。',{yaw:.113}),
  stop('song',4,4.3,'长竿上的百戏人物全是纸糊的。“风动宛若飞仙。”',{yaw:-.083}),
  stop('song',0,4.63,'灯火从山棚铺到寺观，连皇城垛口也点了灯。',{detail:'sg-brooch',yaw:-.043,zoom:.047}),
  stop('song',0,4.52,'十六夜三鼓，一盏小红纱灯球沿索滑到半空。',{detail:'sg-spool',yaw:.032,zoom:.029}),
  stop('song',0,6.04,'鞭声一响，山楼灯烛齐灭。车马向南，相国寺还亮着灯。',{yaw:-.037,zoom:-.051})
]
export const tourDuration=route.reduce((t,v)=>t+v.seconds,0)
export function gesture(step,elapsed){
  const f=Math.min(1,Math.max(0,elapsed/step.seconds))
  const s=f*f*(3-2*f)
  const yaw=s*(step.yaw??.08)
  const scale=1-s*(step.zoom??.074)
  return {yaw,scale}
}
