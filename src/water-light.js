// 视点附近的一池水独立渲染映像。水面高度随柜内水量变化，落水点会拨动反射方向。
import * as T from 'three'
import {Reflector} from 'three/addons/objects/Reflector.js'
import {inletPulse,waterBudget} from './hydraulics.js'
import {waveField} from './water-field.js'
export function reflectingWater(model,u,cam,stone){
  const shader={
    uniforms:{color:{value:null},tDiffuse:{value:null},textureMatrix:{value:null},
      liquid:{value:0},impact:{value:0},wake:{value:0},bucketLift:{value:0}},
    vertexShader:`
      uniform mat4 textureMatrix;
      varying vec4 projected;
      varying vec3 worldPos;
      varying vec2 local;
      void main(){
        worldPos=(modelMatrix*vec4(position,1.)).xyz;
        local=position.xy*2.;
        projected=textureMatrix*vec4(position,1.);
        gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
      }`,
    fragmentShader:waveField+`
      uniform sampler2D tDiffuse;
      uniform float clock,power,liquid,impact,wake,bucketLift;
      uniform vec3 basinContacts[10];
      varying vec3 worldPos;
      varying vec4 projected;
      varying vec2 local;
      void main(){
        bool basin=liquid<.5;
        bool tank=liquid>1.5;
        vec2 p=worldPos.xz;
        vec2 slope=wetSlope(p,clock)*.031;
        slope+=vec2(sin(dot(p,vec2(16.17,8.37))-clock*2.8),sin(dot(p,vec2(-8.11,13.1))+clock*2.6))*.003;
        float foam=0.;
        float edge=1.-max(abs(local.x),abs(local.y));
        if(basin){
          edge=liquid>.11?1.-length(vec2(abs(p.x)-5.5,p.y-15.12))/1.813:1.-length(local);
          if(edge<.0)discard;
          for(int j=0;j<10;j++){
            vec3 droplet=basinContacts[j];
            vec2 d=p-droplet.xy;
            float r=length(d);
            if(r>2.6)continue;
            float amp=droplet.z*exp(-2.45*r);
            float wave=sin(r*42.-clock*19.+float(j)*.87+sin(d.x*11.));
            slope+=.109*amp*wave*d/max(.001,r);
            foam+=exp(-8.7*r)*amp;
          }
        }else if(tank){
          vec2 d=p-vec2(.0,-11.46);
          d.x*=.71;
          float r=length(d),a=exp(-2.67*r);
          vec2 eddy=wetSlope(p*2.92,clock*3.89);
          slope+=d/max(r,.01)*wake*a*.227*sin(r*53.-clock*25.+.24*sin(37.*d.x)+eddy.x*.58);
          slope+=eddy*a*impact*.52;
          float flecks=wetNoise(p*76.+1.37*eddy-clock*5.34);
          float pool=exp(-8.9*abs(d.y)-23.*d.x*d.x);
          foam+=impact*pool*(.286+6.83*pow(flecks,3.5))*(.91+.27*sin(45.*d.x+43.*clock));
        }else{
          vec2 d=p-vec2(0.,-15.42);
          float r=length(d);
          slope+=d/max(.002,r)*bucketLift*.034*sin(r*31.+sin(d.x*6.)-clock*14.)*exp(-1.87*abs(r-.53));
        }
        vec3 v=normalize(cameraPosition-worldPos);
        vec3 n=normalize(vec3(slope.x,1.,slope.y));
        vec3 refl=reflect(-v,n);
        float fres=pow(1.-clamp(dot(n,v),0.,1.),4.);
        vec2 uv=projected.xy/projected.w;
        uv+=slope*(basin?.127:.247)*smoothstep(.001,.049,edge);
        float mask=smoothstep(.0,.025,min(min(uv.x,uv.y),min(1.-uv.x,1.-uv.y)));
        vec3 fromSky=vec3(.036,.062,.101);
        vec3 image=texture2D(tDiffuse,clamp(uv,vec2(.001),vec2(.999))).rgb;
        image=mix(fromSky,min(image,vec3(7.3)),mask);
        vec3 core=mix(vec3(.019,.051,.066),vec3(.04,.118,.146),.51+.35*wetNoise(p*4.+clock*.2));
        core*=.45+.55*smoothstep(0.,.22,edge);
        vec3 liquidColor=core+image*mix(tank?.344:.237,.89,fres);
        float star=pow(max(.0,dot(refl,normalize(vec3(-.41,.67,-.39)))),95.);
        liquidColor+=vec3(.38,.56,.84)*star;
        if(tank){
          for(int side=-1;side<=1;side+=2){
            vec3 light=normalize(vec3(2.812*float(side),23.202,-10.432)-worldPos);
            float shine=pow(max(.0,dot(refl,light)),77.);
            liquidColor+=vec3(2.06,1.09,.39)*shine*(.41+.59*wetNoise(p*23.+clock));
          }
        }
        liquidColor+=vec3(.33,.699,.81)*foam*(.147+wetNoise(p*52.-clock*3.476));
        gl_FragColor=vec4(liquidColor*(.09+.91*power),1.);
      }`}
  const sheet=new Reflector(new T.PlaneGeometry(1,1),{shader,textureWidth:1248,textureHeight:704,clipBias:.0007,multisample:0})
  sheet.name='近水倒影'
  sheet.rotation.x=-Math.PI/2
  sheet.visible=false
  model.group.add(sheet)
  const uniforms=sheet.material.uniforms
  Object.assign(uniforms,{basinContacts:u.basinContacts,clock:u.clock,power:u.power})
  const render=sheet.onBeforeRender
  const pose=new T.Vector3(),rot=new T.Quaternion()
  let lastClock=-1,lastFov=-1,lastKind=-1,lastPhase=-1,lastPower=-1
  sheet.onBeforeRender=function(renderer,scene,camera){
    if(camera!==cam)return
    if(lastClock===u.clock.value&&lastFov===cam.fov&&lastKind===uniforms.liquid.value&&lastPhase===u.phase.value&&lastPower===u.power.value&&pose.distanceToSquared(cam.position)<1e-9&&rot.angleTo(cam.quaternion)<.00001)return
    lastClock=u.clock.value;lastKind=uniforms.liquid.value;lastFov=cam.fov;lastPhase=u.phase.value;lastPower=u.power.value
    pose.copy(cam.position);rot.copy(cam.quaternion)
    const floorOn=stone.visible
    try{
      stone.visible=false
      render.call(this,renderer,scene,camera)
    }finally{stone.visible=floorOn}
  }
  const target=new T.Vector3()
  const reflect=(state,water)=>{
    const {index,quality}=state
    const high=index===8||index===7||(index===5&&cam.position.y>18.6)
    const byPool=state.walk&&Math.hypot(Math.abs(cam.position.x)-5.5,cam.position.z-15.12)<9
    const near=index===1||index===2||byPool
    sheet.visible=quality!=='fast'&&(near||high||index===5)
    if(!sheet.visible)return
    if(byPool){
      target.set(0,.325,15.12);sheet.scale.set(14.626,3.626,1)
      uniforms.liquid.value=.25
    }else if(near){
      const c=model.info.jets[index-1].pool
      target.set(c[0],.325,c[2]);sheet.scale.set(3.626,3.626,1)
      uniforms.liquid.value=0
    }else if(high){
      target.set(0,20.997+waterBudget.depth*water.level,-11.1)
      sheet.scale.set(5.395,3.288,1)
      uniforms.liquid.value=2
      const t=water.t
      uniforms.impact.value=inletPulse(t)
      uniforms.wake.value=Math.max(...[0,.22,.47,.68,.93,1.19].map(delay=>inletPulse(t-delay)*Math.exp(-2.044*delay)))
    }else{
      target.set(0,1.812,-15.89);sheet.scale.set(4.21,2.244,1)
      uniforms.liquid.value=1
      uniforms.bucketLift.value=Math.max(0,1-10*water.lift)
    }
    sheet.visible=cam.position.y>target.y+.035&&target.distanceTo(cam.position)<35
    sheet.position.copy(target)
  }
  reflect.sheet=sheet
  return reflect
}

// 在水层第一次落笔时取下背后的木槽、灯和水柜。倒影相机与流畅档不占用这次拷贝。
// 两面水帘共用同一张背景，以免把上一面的高光再次折射进去。
export function refractingWater(wet,camera,state,jets){
  let snapshot,seen=-1
  const material=wet[0].mesh.material
  const springs=jets.map(j=>j.streams[0].mesh.material)
  const layers=[material,...springs]
  const near=new T.Vector3(0,23.1,-13.12)
  const dispose=()=>{
    snapshot?.dispose()
    snapshot=null;seen=-1
    for(const m of layers){
      m.uniforms.liquidBackdrop.value=null
      m.uniforms.transmit.value=0
    }
  }
  for(const mat of layers){
    mat.addEventListener('dispose',dispose)
    mat.onBeforeRender=(renderer,scene,eye)=>{
      const rt=renderer.getRenderTarget()
      const use=eye===camera&&state.quality!=='fast'&&rt?.depthTexture&&rt.texture.type===T.HalfFloatType&&
        !rt.samples&&rt.width>0&&rt.height>0
      const behind=camera.position.distanceToSquared(near)<172
      const atFront=Math.hypot(Math.abs(camera.position.x)-6,camera.position.y-3.7,camera.position.z-13)<15.8
      const needed=mat===material?behind:atFront
      const u=mat.uniforms
      if(!use||!needed){
        u.transmit.value=0
        if(eye===camera&&snapshot&&(!use||(!behind&&!atFront)))dispose()
        return
      }
      const frame=renderer.info.render.frame
      if(!snapshot||rt.width!==snapshot.image.width||rt.height!==snapshot.image.height){
        dispose()
        snapshot=new T.FramebufferTexture(rt.width,rt.height)
        snapshot.type=rt.texture.type
        snapshot.minFilter=snapshot.magFilter=T.LinearFilter
      }
      if(seen!==frame){
        renderer.copyFramebufferToTexture(snapshot)
        seen=frame
      }
      u.transmit.value=1
      u.liquidBackdrop.value=snapshot
      u.pixelStep.value.set(1/rt.width,1/rt.height)
      mat.uniformsNeedUpdate=true
    }
  }
  return dispose
}
