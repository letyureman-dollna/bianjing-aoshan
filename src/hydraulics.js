import * as T from 'three'
import {waveField} from './water-field.js'

const {sin,cos,sqrt,PI,max,min,abs}=Math
const step=(a,b,t)=>T.MathUtils.smoothstep(t,a,b)
const gravity=9.81
const innerBase=.386,innerLip=.471,bottom=-.46,rim=.58
const slope=(innerLip-innerBase)/(rim-bottom),r0=innerBase-bottom*slope
const fullHeight=.414
const fluidRadius=h=>r0+slope*h
const topR=fluidRadius(fullHeight)
// 理想化的循环水量。提桶按内锥台计，水柜按模型内水面计，允许通过阀门的时间等于开度积分。
export const waterBudget={
  volume:PI*(fullHeight-bottom)*(innerBase**2+topR**2+innerBase*topR)/3,
  area:5.396*3.29,depth:1.066,valveSeconds:16-(13.07+13.66)/2+(9.1+9.55)/2
}
waterBudget.stroke=waterBudget.volume/(waterBudget.area*waterBudget.depth)
waterBudget.oneFlow=waterBudget.volume/(10*waterBudget.valveSeconds)
export function bucketTip(t){
  return 1.771*(step(5.854,7.112,t)-step(7.176,7.586,t))
}
function overflow(t){
  return step(6.186,6.443,t)-step(6.647,6.786,t)
}
export const inletPulse=t=>overflow(t-1.131)
// 拨叉和侧耳绕同一轴转动。桶心的平移量由侧耳相对桶心的位置直接求出。
export function tipOffset(a,winch){
  const [,y,z]=winch.journal,c=1-cos(a),s=sin(a)
  const dy=y*c+z*s,dz=z*c-y*s
  const bail=-Math.asin(dz/winch.bow)
  return {dy,dz,bail,paid:dy+winch.bow*(cos(bail)-1)}
}

// 水面为世界水平面和锥形桶壁的交线。桶翻转时，溢流以较低的桶沿为界。
// 近似的自由表面仅用于运动展示，不推断真实的宋代水量或工法。
function slice(angle,t){
  const c=cos(angle),s=sin(angle)
  const fill=t<6.8?1:step(13.705,14.046,t)
  const active=angle<1.47&&fill>.001
  const h=(bottom+fill*(fullHeight-bottom))*c
  const chord=overflow(t)*(.281+.022*sin(73*t))
  const y=min(h,rim*c-sqrt(innerLip*innerLip-chord*chord)*s+.001)
  if(!active)return {y:0,lo:0,hi:0,c,s,active}
  const left=(y*s-r0-slope*y*c)/(c+slope*s)
  const right=(y*s+r0+slope*y*c)/max(.0001,c-slope*s)
  const lo=max(left,(bottom-y*c)/max(.0001,s))
  const hi=min(right,(rim-y*c)/max(.0001,s))
  return {y,lo,hi,c,s,active:hi>lo+.00001}
}

function surface(group,tag,rows,cols,m,kind){
  const geo=new T.BufferGeometry()
  const pos=new T.BufferAttribute(new Float32Array((rows+1)*(cols+1)*3),3).setUsage(T.DynamicDrawUsage)
  const idx=[]
  for(let i=0;i<rows;i++)for(let j=0;j<cols;j++){
    const a=i*(cols+1)+j,b=a+cols+1
    idx.push(a,b,a+1,b,b+1,a+1)
  }
  const flow=[]
  for(let i=0;i<=rows;i++)for(let j=0;j<=cols;j++)flow.push(i/rows,j/cols,kind)
  geo.setAttribute('streamUV',new T.Float32BufferAttribute(flow,3))
  geo.setAttribute('position',pos);geo.setIndex(idx)
  const mesh=new T.Mesh(geo,m);mesh.name=tag;mesh.frustumCulled=false;mesh.renderOrder=4
  group.add(mesh)
  return {mesh,rows,cols,pos,idx,finish(on){
    mesh.visible=on;pos.needsUpdate=true
    if(on||!geo.attributes.normal)geo.computeVertexNormals()
  }}
}
function streamMaterial(u){
  const uniforms={...u,transmit:{value:0},liquidBackdrop:{value:null},pixelStep:{value:new T.Vector2()}}
  return new T.ShaderMaterial({uniforms,side:T.DoubleSide,transparent:true,depthWrite:false,
    vertexShader:`
      attribute vec3 streamUV;
      varying vec3 P,N,flow;
      void main(){
        P=position;N=normal;flow=streamUV;
        gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
      }`,
    fragmentShader:waveField+`
      varying vec3 P,N,flow;
      uniform float clock;
      uniform sampler2D liquidBackdrop;
      uniform vec2 pixelStep;
      uniform float transmit;
      void main(){
        vec3 v=normalize(cameraPosition-P);
        vec3 n=normalize(N+vec3(1e-6,2e-6,3e-6));
        bool spray=abs(flow.z-4.)<.01;
        bool stream=abs(flow.z-1.)<.01||abs(flow.z-3.)<.01;
        bool bed=abs(flow.z-2.)<.01;
        bool pouring=stream||bed;
        float speed=stream?(flow.z<2.?2.94:2.74):bed?1.87:.47;
        float s=flow.x-speed*clock;
        vec2 stillUV=vec2(P.x,P.z-P.y*.36);
        vec2 m=pouring?vec2(P.x*1.21+.035*sin(s*17.4+P.z),s*.327):stillUV;
        vec2 noise=wetSlope(m,clock*2.21);
        float fine=wetNoise(m*48.4-2.*noise+clock*1.74);
        float crest=wetNoise(17.71*m+noise);
        float strip=abs(flow.y*2.-1.);
        float edge=stream&&flow.z<2.?pow(abs(sin(6.283185*flow.y)),12.):smoothstep(.83,.99,strip);
        float disturbance=stream?.377:bed?.201:.131;
        vec2 shift=disturbance*(noise+.28*(fine-.5));
        n=normalize(n+vec3(shift.x,shift.y*.63,shift.y));
        float f=pow(1.-abs(dot(n,v)),2.4);
        vec3 dir=reflect(-v,n);
        float flash=pow(abs(dot(dir,normalize(vec3(.83,.41,.36)))),17.);
        float key=pow(max(0.,dot(dir,normalize(vec3(-.68,.71,-.35)))),13.);
        float sheen=pow(max(0.,dir.y),17.);
        float ribbon=pow(smoothstep(.38,.86,crest+.114*fine),3.);
        float glint=pow(smoothstep(.46,.86,fine+.31*crest),4.);
        vec3 c=mix(vec3(.009,.058,.09),vec3(.317,.702,.836),f);
        c+=vec3(.209,.447,.71)*(sheen+.31*ribbon+.071);
        c+=vec3(1.06,.467,.158)*flash*(.92+2.3*glint);
        c+=vec3(1.1,.68,.329)*key*(.29+2.2*ribbon);
        c+=vec3(.85,1.,1.24)*glint*(.143+.62*f+.49*ribbon);
        if(pouring)c+=vec3(.387,.744,.897)*(edge*(.19+.58*glint)+ribbon*.197);
        if(spray)c+=vec3(.62,.86,1.07)*(.99+2.24*glint);
        float alpha=spray?.868:clamp(.425+.241*crest+.38*f+.13*glint,.0,.97);
        if(!pouring&&!spray)c=mix(c,vec3(.021,.079,.122),.32);
        if(flow.z<.5)c*=.742;
        if(transmit>.5&&!spray){
          // 使用沿水路移动的多频扰动，把槽内亮纹和落水时拉长的波纹分开。
          vec2 uv=gl_FragCoord.xy*pixelStep;
          vec2 strand=stream?vec2(P.x*1.47,s*.181):bed?vec2(P.x,s*.666):stillUV;
          vec2 grain=wetSlope(strand*2.17+noise*.022,clock*1.21);
          float micro=wetNoise((strand+grain*.014)*123.8+clock*.864);
          vec2 ripple=grain*.72+noise*.47;
          float slip=wetNoise(vec2(76.*P.x+noise.x,6.7*s+grain.y));
          float bright=pow(micro,4.)*pow(.53+slip,2.);
          vec2 slope=vec2(n.x,n.z*.76+n.y*.32)+ripple*.84;
          float distortion=stream?.042:bed?.019:.011;
          vec2 shiftPx=distortion*vec2(pixelStep.x/pixelStep.y,1.)*slope;
          vec2 loc=clamp(uv+shiftPx,vec2(.003),vec2(.997));
          vec2 stepPx=vec2(pixelStep.x*1.39,pixelStep.y*1.85);
          vec3 through=texture2D(liquidBackdrop,loc).rgb*.52;
          through+=texture2D(liquidBackdrop,loc+stepPx).rgb*.24;
          through+=texture2D(liquidBackdrop,loc-stepPx).rgb*.24;
          through=min(through,vec3(6.))*vec3(.66,.83,.89);
          vec3 microN=normalize(n+vec3(grain.x,grain.y*.63,micro-.47)*.236);
          vec3 r=reflect(-v,microN);
          float facing=clamp(abs(dot(microN,v)),0.,1.);
          float fresnel=.026+.963*pow(1.-facing,4.14);
          vec3 sky=vec3(.022,.097,.172)+vec3(.13,.27,.37)*smoothstep(-.05,.67,r.y);
          vec3 reflection=sky*(.732+1.36*glint+.65*slip);
          for(int side=-1;side<=1;side+=2){
            vec3 lamp=normalize(vec3(float(side)*2.332,24.09,-14.413)-P);
            float dotLight=max(0.,dot(r,lamp));
            reflection+=vec3(7.85,4.18,1.41)*(pow(dotLight,34.)*.48+pow(dotLight,118.));
          }
          float bubble=pow(smoothstep(.39,.96,micro+.32*crest-.13*slip),3.);
          float aerated=stream?.131+.47*flow.x+.43*smoothstep(.767,1.,flow.x):bed?.24:.048;
          vec3 fleck=vec3(.69,.875,.96)*(bubble*1.23+bright*.53)*aerated;
          float shade=stream?.41:bed?.49:.52;
          vec3 depth=mix(through,vec3(.009,.055,.091),shade);
          c=mix(depth,reflection,.137+.83*fresnel)+fleck+
            vec3(.27,.394,.48)*((.115+glint*.234)*ribbon+key*.131);
          c+=vec3(1.,.651,.318)*flash*(.19+bright*.71);
          c+=vec3(.764,1.,1.21)*pow(max(r.y,0.),36.)*(.141+glint*.7);
          if(stream)c+=vec3(.19,.283,.35)*edge*(.177+slip*.343);
          if(!stream&&!bed)c*=vec3(.748,.708,.671);
          alpha=stream?.861:bed?.811:.906;
          if(stream&&flow.z>2.)alpha*=1.-.38*edge*smoothstep(.53,.9,micro);
        }
        gl_FragColor=vec4(c,alpha);
      }`})
}
export function bucketSpill(group,info,u){
  const m=streamMaterial(u)
  const liquid=surface(group,'桶中水面',38,14,m,0)
  const lipFlow=surface(group,'桶沿溢流',39,22,m,1)
  const canal=surface(group,'槽中行水',44,20,m,2)
  const splash=surface(group,'入柜水花',26,20,m,3)
  const foam=surface(group,'槽中飞沫',26,39,m,4)
  const tri=[]
  for(let i=0;i<180;i++){
    const b=i*6
    for(let v=0;v<4;v++)tri.push(b+v,b+(v+1)%4,b+4,b+(v+1)%4,b+v,b+5)
  }
  foam.idx=tri;foam.mesh.geometry.setIndex(tri)
  const bend=surface(group,'水漫桶沿',10,22,m,5)
  const parts=[liquid,lipFlow,canal,splash,foam,bend]
  const {maxHeight,bucket}=info.winch
  function update(state,container){
    const {t}=state,a=bucketTip(t)
    const shift=tipOffset(a,info.winch)
    container.position.y+=shift.dy
    container.position.z=bucket[2]+shift.dz
    container.rotation.x=a
    const level=slice(a,t),bp=container.position
    let cursor=0
    for(let i=0;i<=liquid.rows;i++){
      const u=.5-.5*cos(i/liquid.rows*PI)
      const z=level.lo+u*(level.hi-level.lo)
      const localY=level.y*level.c+z*level.s
      const localZ=-level.y*level.s+z*level.c
      const half=level.active?sqrt(max(0,fluidRadius(localY)**2-localZ*localZ))+.0003:0
      for(let j=0;j<=liquid.cols;j++){
        const f=2*j/liquid.cols-1
        const ripple=.0049*(1-f*f)*sin(u*15.-19*t+f*3)*sin(u*PI)
        liquid.pos.setXYZ(cursor++,bp.x+half*f,bp.y+level.y+(level.active?ripple:0),bp.z+z)
      }
    }
    liquid.finish(level.active)

    // 分段累计流动延迟。倾倒已经停止时，仍有一段水在槽中前进。
    let active=false
    cursor=0
    for(let i=0;i<=lipFlow.rows;i++){
      const u=i/lipFlow.rows,at=t-.313*u
      const pulse=overflow(at),tilt=bucketTip(at),c=cos(tilt),s=sin(tilt)
      const width=pulse*(.281+.022*sin(73*at+3.4*u))*(1-.287*u)
      const {dy,dz}=tipOffset(tilt,info.winch)
      const y=maxHeight+dy+rim*c
      const z=bucket[2]+dz+rim*s
      active||=pulse>.0005
      for(let j=0;j<=lipFlow.cols;j++){
        const theta=PI*2*j/lipFlow.cols
        const x=width*sin(theta)
        const inner=sqrt(max(0,innerLip**2-x*x))
        const fromY=y-(inner-.014*pulse)*s+.017*pulse,fromZ=z+inner*c
        const bend=.040*sin(38*at+u*15.4)*u*pulse
        const gap=max(.023,fromY-22.735)
        const duration=(sqrt(.76**2+2*gravity*gap)-.76)/gravity
        const time=u*duration
        const radius=(.029+.022*sin(42*at+13*u))*min(1,4*u)*pulse*cos(theta)
        const drift=.012*sin(theta*3+53*at)*u*pulse
        lipFlow.pos.setXYZ(cursor++,x+drift,fromY-.76*time-.5*gravity*time*time+radius*u,
          fromZ*(1-u)-14.04*u+bend+radius)
      }
    }
    lipFlow.finish(active)
    // 横向的弧面把桶内水平截面接到向下的水帘，在厚木沿外保留一小段圆角。
    cursor=0
    const pulse=overflow(t)
    const chord=pulse*(.281+.022*sin(73*t))
    for(let i=0;i<=bend.rows;i++){
      const q=i/bend.rows
      for(let j=0;j<=bend.cols;j++){
        const v=2*j/bend.cols-1
        const x=v*chord
        const r=sqrt(innerLip**2-x*x)
        const worldY=bp.y+rim*level.c-r*level.s
        const worldZ=bp.z+rim*level.s+r*level.c
        const toward=bp.z+level.hi-.055*pulse*(1-v*v)
        const from=level.active?bp.y+level.y:worldY
        const y=from*(1-q)+worldY*q+pulse*(.044*sin(PI*q)+.005-.063*q*q)
        const z=toward*(1-q)+worldZ*q+pulse*(.024*sin(PI*q)+.014*q)
        bend.pos.setXYZ(cursor++,bp.x+x*(1.038-.077*q),y,z)
      }
    }
    bend.finish(pulse>.0001&&level.active)
    cursor=0;active=false
    for(let i=0;i<=canal.rows;i++){
      const u=i/canal.rows
      const p=overflow(t-.309-.476*u)
      active||=p>.0005
      for(let j=0;j<=canal.cols;j++){
        const f=2*j/canal.cols-1
        const x=f*p*min(.523,.294+u*.78)
        const z=-14.197+1.999*u
        const wave=.011*sin(23*z+5*f-62*t)+.016*sin(33*x+16*z-26*t)
        const h=22.676+p*(.069+wave*(1-step(.88,1,u))+.052*(1-u)**3)
        canal.pos.setXYZ(cursor++,x,h,z)
      }
    }
    canal.finish(active)
    const base=20.99+waterBudget.depth*state.level
    cursor=0;active=false
    for(let i=0;i<=splash.rows;i++){
      const u=i/splash.rows,p=overflow(t-.785-.346*u)
      active||=p>.0005
      for(let j=0;j<=splash.cols;j++){
        const f=2*j/splash.cols-1,x=.523*p*f*(1-.413*u)
        const y=22.676+p*.069+(base-.031-22.676-p*.069)*u*u+.015*p*sin(18*x-31*t)*u
        const z=-12.198+.743*u+.029*p*sin(37*x+19*u-t*31)*u
        splash.pos.setXYZ(cursor++,x,y,z)
      }
    }
    splash.finish(active)
    cursor=0;active=false
    for(let j=0;j<180;j++){
      const atom=j<76
      const u=(j*.618033989+t*(2.707+.745*cos(93*j)))%1
      const p=overflow(t-(atom?.297:1.131)-.289*u)
      const theta=j*47.211,spread=(.107+.257*u)*sin(theta)
      const x=spread+.156*cos(j*17.301)
      const z=(atom?-14.13:-11.512)+.313*u+.155*cos(theta)
      const y=(atom?22.76:base+.014)+(.046+.196*abs(sin(17*j)))*4*u*(1-u)
      const r=p*(.004+.012*abs(cos(83.*j)))
      active||=p>.0001
      for(let k=0;k<4;k++)foam.pos.setXYZ(cursor++,x+r*cos(k*PI/2),y,z+r*sin(k*PI/2))
      foam.pos.setXYZ(cursor++,x,y+r*1.54,z);foam.pos.setXYZ(cursor++,x,y-r*1.54,z)
    }
    foam.finish(active)
    return {level,tilt:a,shift}
  }
  return {parts,update}
}
