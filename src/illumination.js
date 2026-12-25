// 灯序岩壁与街灯共用时间轴。值域之外的两端留作完全熄灭与全亮。
export const sequencing=`
  uniform float chapter;
  uniform float direction;
  uniform float phase;
  uniform float power;
  float lampOrder(vec3 p) {
    return clamp(abs(p.x)/40.+p.y*.008,0.,1.);
  }
  float kindle(float order,float radius) {
    float value=mix(order,1.-order,direction);
    return smoothstep(value-radius,value+radius,phase);
  }
  float ambience(vec3 p) {
    return (.062+.938*kindle(lampOrder(p),.129))*power;
  }
`
export function strength(u,p){
  const clamp=x=>Math.max(0,Math.min(1,x))
  const a=clamp(Math.abs(p.x)/40+p.y*.008)
  const t=clamp(.5+(u.phase.value-(u.direction.value?1-a:a))/.258)
  return (.062+.938*t*t*(3-2*t))*u.power.value
}
