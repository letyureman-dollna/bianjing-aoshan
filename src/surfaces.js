import * as T from 'three'
import {Reflector} from 'three/addons/objects/Reflector.js'
import {tex} from './data.js'
import {finishes,lacquer} from './dragon-glaze.js'
import {glints} from './gilding.js'
import {microRelief} from './lanterns.js'
import {roofGlaze} from './roof-glaze.js'
import {sequencing} from './illumination.js'

const fieldSource=`
  uniform highp sampler3D field;
  uniform highp sampler3D cityField;
  ${sequencing}
  uniform float clock;
  varying vec3 vRoom;
  vec3 irradianceAt(vec3 position){
    vec3 p=(position+vec3(48.5,2.5,32.5))/vec3(96.,64.,104.);
    vec3 a=texture(field,p).rgb;
    vec3 b=chapter>5.5?vec3(0.):texture(cityField,p).rgb;
    float edge=1.-smoothstep(.46,.52,max(abs(p.x-.5),abs(p.z-.5)));
    return (a*a*ambience(position)+b*b*(.17+power*.52))*3.*edge;
  }
`
export function makeSurfaces(palette,maps,u){
  const materials={}
  for (const [k,[co,metal,rough,glow,surface]] of Object.entries(palette)){
    let params={color:'#'+co,roughness:rough,metalness:metal,side:T.DoubleSide}
    const atlas=['silk','weaves','blossom','gesso','kasaya','dragon'].includes(surface)
    const dragon=surface==='dragon',iris=k==='dragonIris'
    const gauzeSilk=surface==='kasaya'
    const windPaper=k.startsWith('kite')
    const porcelain=surface==='gesso'
    const jewel=['ricePearl','kingfisher','lapis','coral','celadon','pupil','tooth','dragonPupil','dragonIris','dragonEyeWhite','dragonIvory'].includes(k)
    if(gauzeSilk||porcelain||dragon){
      const f=porcelain?.06:iris?.165:.619
      params.normalMap=porcelain?maps.satinnormal:dragon?maps.dragonNormal:maps.kasayaNormal
      params.normalScale=new T.Vector2(f,-f)
    }
    const fired=k.startsWith('kiln')
    if(fired)params.map=maps.fired
    const paper=k.startsWith('paper')
    const gauze=k==='redGauze'||k==='rougeVeil'
    const hand=k==='handBlue'||k==='handAmber'
    const shade=gauze||k==='litCloth'||k==='paintedPane'||k==='poemSilk'||hand
    if(surface){
      if(atlas)params.map=maps[surface]
      else{
        params.map=maps[surface+'color'];params.normalMap=maps[surface+'normal'];params.roughnessMap=maps[surface+'rough']
        const n=surface==='satin'?.22:surface==='roughwood'?.53:surface==='patina'?.37:.74
        params.normalScale=new T.Vector2(n,-n)
      }
    }
    if(glow){
      params.emissive='#'+co
      params.emissiveIntensity=glow*(windPaper?.44:1)
      if(k==='paintedPane'){params.emissive=0xffe0bc;params.emissiveIntensity=1.912}
      if(k==='poemSilk')params.emissiveIntensity=2.07
      if(atlas)params.emissiveMap=maps[surface]
    }
    let mat=new T.MeshStandardMaterial(params)
    mat.name=k
    const pigment=finishes[k]||0
    const isWindow=k==='window'
    const glass=k.endsWith("Ice")
    const water=k==='water'
    const precious=["gold","oldgold","gilt","warmgold","chased","brassShadow","wovenGold"].includes(k)
    const jade=["tile","teal","jade","lion","turquoise","eaves","porcelain","ivory"].includes(k)
    mat.customProgramCacheKey=()=>[surface||'-',paper,isWindow,glow>0,atlas,glass,precious,jade,water,gauze,shade,windPaper,jewel,pigment,fired,k==="kilnBody",hand].join('.')
    mat.onBeforeCompile=sh=>{
      Object.assign(sh.uniforms,u)
      sh.vertexShader='varying vec3 vRoom;\n'+sh.vertexShader.replace('#include <project_vertex>',`
          #include <project_vertex>
          vec4 wp=vec4(transformed,1.);
          #ifdef USE_INSTANCING
            wp=instanceMatrix*wp;
          #endif
          vRoom=(modelMatrix*wp).xyz;`)
      sh.fragmentShader=fieldSource+sh.fragmentShader
      sh.fragmentShader=sh.fragmentShader.replace('#include <lights_fragment_maps>',`
        #include <lights_fragment_maps>
        vec3 lfield=irradianceAt(vRoom);
        vec3 normWorld=inverseTransformDirection(normal,viewMatrix);
        vec3 bounced=irradianceAt(vRoom+.8*normWorld);
        irradiance+=(1.38*lfield+2.76*bounced);
        radiance+=bounced*.74;
        if(chapter<.5&&abs(vRoom.y-1.36)<.003&&normWorld.y>.9){
          vec2 v=vRoom.xz-vec2(sign(vRoom.x)*8.46,9.67);
          float r=length(v);
          float phi=atan(v.y,v.x);
          float lotus=abs(r-(2.27+.189*cos(phi*18.)));
          float inlay=min(abs(r-2.562),min(abs(r-2.618),lotus));
          float stripe=1.-smoothstep(.009,.016+fwidth(r),inlay);
          float trim=step(r,2.89);
          material.diffuseColor*=mix(vec3(1.),vec3(.56,.33,.234),stripe*trim);
          radiance+=vec3(.374,.224,.11)*stripe*trim;
        }
        if(chapter<.5&&vRoom.y>17.){
          vec2 fromMast=vec2(abs(vRoom.x)-22.9,vRoom.z-15.);
          float paperLight=(1.-smoothstep(3.75,5.5,length(fromMast)))*smoothstep(17.2,21.,vRoom.y);
          ${windPaper?`
          float outside=sign(abs(vRoom.x)-22.9);
          vec3 lanternDir=normalize(vec3(outside*sign(vRoom.x),.79,.42));
          float facingLamp=max(0.,dot(lanternDir,normWorld));
          float facingSky=max(0.,dot(normalize(vec3(-.46,.61,.45)),normWorld));
          // 相邻挑灯沿纸面掠过，天光在折痕的背面托出轮廓。
          irradiance+=vec3(4.01,1.764,.529)*(.024+.976*facingLamp)*paperLight*ambience(vRoom);
          irradiance+=vec3(.38,.51,.746)*facingSky;
          radiance+=vec3(.612,.29,.135)*facingLamp*ambience(vRoom);
          `:'irradiance+=vec3(2.94,1.51,.636)*paperLight*(.67+.33*normWorld.z)*ambience(vRoom);'}

        }
        float edging=pow(1.-max(0.,dot(normal,normalize(vViewPosition))),3.);
        radiance+=vec3(.07,.154,.25)*edging;
        ${jade?'radiance+=vec3(.13,.364,.477)*edging; irradiance+=vec3(.056,.114,.16);':''}
        ${precious?'radiance+=vec3(.23,.172,.094)*edging; irradiance+=vec3(.131,.094,.033);':''}
        ${glass?`
          float caustic=pow(.5+.5*sin(vRoom.y*9.1+sin(vRoom.x*2.36+clock*.27)*2.),3.);
          irradiance+=vec3(.04,.35,.63)*caustic;
          radiance+=vec3(.33,.68,.92)*edging*(1.8+caustic);
          totalEmissiveRadiance*=.26+edging*1.62+.27*caustic;
        `:''}
      `)
      if((precious||jewel)&&!fired){
        // 副景采用同一环境里的暖灯和冷天反光，只在近处的金属和珠面补亮斑。
        sh.fragmentShader=glints+sh.fragmentShader.replace('#include <aomap_fragment>',`
          #include <aomap_fragment>
          float detailLight=(1.-smoothstep(2.5,8.,length(vViewPosition)))*max(step(.5,chapter),smoothstep(66.,73.,vRoom.z));
          reflectedLight.indirectSpecular+=festivalGlints(normal,vViewPosition,roughnessFactor,metalnessFactor,diffuseColor.rgb,ambience(vRoom))*.557*detailLight;
          reflectedLight.indirectDiffuse+=diffuseColor.rgb*vec3(.242,.119,.051)*detailLight*ambience(vRoom);
        `)
      }
      if(water){
        sh.fragmentShader='uniform vec3 basinContacts[10];\n'+sh.fragmentShader.replace('#include <normal_fragment_maps>',`
          #include <normal_fragment_maps>
          vec2 current=vec2(0.);
          float foam=0.;
          if(vRoom.y<.35){
            for(int k=0;k<10;k++){
              vec3 contact=basinContacts[k];
              vec2 q=vRoom.xz-contact.xy;
              float r=length(q);
              float dist=exp(-2.86*r);
              float pressure=sin(r*54.-clock*23.+float(k)*1.132+.2*sin(q.x*31.))*dist;
              current+=contact.z*.231*pressure*q/max(.01,r);
              foam+=contact.z*exp(-r*13.)*abs(pressure);
            }
          }
          current+=vec2(.02*cos(vRoom.x*27.+clock*3.41),.026*sin(vRoom.z*24.-2.17*clock));
          normal=normalize(normal+mat3(viewMatrix)*vec3(current.x,.0,current.y));
        `).replace('#include <emissivemap_fragment>',`
          #include <emissivemap_fragment>
          vec3 eyeToWater=normalize(vRoom-cameraPosition);
          vec3 wn=inverseTransformDirection(normal,viewMatrix);
          vec3 reflected=reflect(eyeToWater,wn);
          float sparkle=pow(max(0.,reflected.y),22.);
          float warmEdge=pow(.5+.5*sin(19.*reflected.x+3.14*cos(10.*reflected.z)),12.);
          totalEmissiveRadiance+=vec3(.65,1.48,1.79)*foam+vec3(.13,.29,.47)*sparkle+vec3(.46,.277,.096)*warmEdge*(.24+length(current)*4.61);
        `)
      }
      if(shade){
        sh.fragmentShader=microRelief+'uniform sampler2D loom;\n'+sh.fragmentShader
          .replace('#include <color_fragment>',`
            #include <color_fragment>
            float silkNear=1.-smoothstep(3.,13.,length(vViewPosition));
            vec3 thread=texture2D(loom,vMapUv*${atlas?'vec2(1.24,1.24)':'vec2(.896,.371)'}).rgb;
            diffuseColor.rgb*=1.+.274*silkNear*(thread.b-.512);
          `).replace('#include <normal_fragment_maps>',`
            #include <normal_fragment_maps>
            normal=brushedNormal(-vViewPosition,normal,thread.r,.000814*silkNear);
          `).replace('#include <emissivemap_fragment>',`
            #include <emissivemap_fragment>
            totalEmissiveRadiance*=mix(1.,.542+.602*pow(min(1.,abs(dot(normal,normalize(vViewPosition)))),1.479),silkNear*${hand?'1.':'step(5.5,chapter)'});
            totalEmissiveRadiance*=1.+silkNear*(.561*(thread.g-.51)+.183*(thread.b-.481));
          `)
      }
      if(fired)roofGlaze(sh,k==='kilnBody')
      if(pigment)lacquer(sh,maps.groundPigment,pigment)
      if(jewel||gauzeSilk||porcelain||dragon){
        sh.fragmentShader=sh.fragmentShader.replace('#include <lights_physical_fragment>',`
          ${dragon&&!iris?`
          float foil=smoothstep(.186,.843,diffuseColor.r);
          metalnessFactor=mix(.047,.498,foil);
          roughnessFactor-=.106*foil;
          `:''}
          ${gauzeSilk?`
          float stitch=smoothstep(.117,.457,min(diffuseColor.r,diffuseColor.g));
          metalnessFactor=mix(.029,${windPaper?'.126':'.393'},stitch);
          roughnessFactor-=.164*stitch;
          vec2 threads=vMapUv*vec2(4410.,4580.);
          vec2 fine=1.-smoothstep(vec2(1.),vec2(3.2),fwidth(threads));
          diffuseColor.rgb*=1.+dot(fine*cos(threads),vec2(.021,.032));
          `:''}
          #include <lights_physical_fragment>
        `).replace('#include <lights_fragment_end>',`
          #include <lights_fragment_end>
          float edgeGlint=pow(1.-max(0.,dot(normal,normalize(vViewPosition))),3.2);
          ${gauzeSilk?'reflectedLight.indirectSpecular+=edgeGlint*vec3(.188,.114,.058)*(.31+stitch);':''}
          ${dragon&&!iris?'reflectedLight.indirectSpecular+=edgeGlint*mix(vec3(.026,.073,.073),vec3(.224,.147,.061),foil);':''}
          ${jewel?'reflectedLight.indirectSpecular+=edgeGlint*vec3(.249,.283,.348);':''}
          ${porcelain?'reflectedLight.indirectDiffuse+=diffuseColor.rgb*vec3(.056,.032,.021)*ambience(vRoom);':''}
        `)
      }
      if(surface&&!atlas){
        sh.fragmentShader=sh.fragmentShader.replace('#include <map_fragment>',`
          vec3 canvas=texture2D(map,vMapUv).rgb;
          diffuseColor.rgb*=mix(vec3(1.),canvas*${surface==='satin'?'1.32':surface==='roughwood'?'3.22':'1.94'},${surface==='mountain'?'.79':surface==='roughwood'?'.88':surface==='patina'?'.47':'.46'});
        `).replace('#include <roughnessmap_fragment>','float roughnessFactor=roughness*(.69+.43*texture2D(roughnessMap,vRoughnessMapUv).g);')
      }
      if(glow){
        sh.fragmentShader=sh.fragmentShader.replace('#include <emissivemap_fragment>',`
          #include <emissivemap_fragment>
          float t=dot(vRoom,vec3(17.529,1.63,.74));
          float flicker=.971+.023*sin(3.82*clock+t*.21)+.014*cos(6.181*clock-.15*t);
          float activeGlow=ambience(vRoom);
          totalEmissiveRadiance*=flicker*activeGlow;
          ${gauze?`
            float facingS=max(.0,dot(normal,normalize(vViewPosition)));
            vec2 th=vMapUv*vec2(622.,894.);
            vec2 lines=.5+.5*cos(th);
            vec2 smoothLine=mix(lines,vec2(.5),smoothstep(vec2(.7),vec2(3.44),fwidth(th)));
            float yarn=.939+.073*smoothLine.x*smoothLine.y;
            totalEmissiveRadiance*=yarn*vec3(.97,2.1,1.36)*(.378+1.028*pow(facingS,1.8));
          `:''}
          ${paper?`
            float center=pow(max(0.,dot(normal,normalize(vViewPosition))),2.25);
            float rib=pow(.5+.5*cos(vRoom.y*84.),6.);
            totalEmissiveRadiance*=(.25+.81*center)*(.96-.093*rib);
            totalEmissiveRadiance+=vec3(.297,.113,.025)*center*center*activeGlow;
          `:''}
          ${isWindow?`totalEmissiveRadiance*=.58+.26*cos((vRoom.y+vRoom.x)*.87)+.062*cos(t*2.);`:''}
        `)
      }
    }
    materials[k]=mat
  }
  return materials
}
export function makeFloor(maps,u,width=896,height=512){
  const options={textureWidth:width,textureHeight:height,multisample:0,clipBias:.002,shader:{
    uniforms:{color:{value:null},tDiffuse:{value:null},textureMatrix:{value:null}},
    vertexShader:`
      uniform mat4 textureMatrix;
      varying vec4 vCoord;
      varying vec3 vRoom;
      void main(){
        vCoord=textureMatrix*vec4(position,1.);
        vRoom=(modelMatrix*vec4(position,1.)).xyz;
        gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
      }
    `,
    fragmentShader:fieldSource+`
      uniform sampler2D tDiffuse;
      uniform sampler2D slabs;
      uniform sampler2D rough;
      uniform sampler2D normalTex;
      varying vec4 vCoord;
      void main(){
        vec2 p=vRoom.xz*.131;
        vec3 stone=texture2D(slabs,p).rgb;
        vec2 r=texture2D(normalTex,p).rg*2.-1.;
        vec2 rn=texture2D(normalTex,p*.184).rg*2.-1.;
        float roughness=texture2D(rough,p).g;
        vec3 v=normalize(cameraPosition-vRoom);
        float fr=pow(1.-max(.0,v.y),3.);
        float wet=clamp(.34+.8*texture2D(slabs,p*.22).g-.27*roughness+.82*fr,0.,1.);
        vec2 q=vCoord.xy/vCoord.w;
        q+=r*vec2(.029,.119)+rn*vec2(.024,.091);
        vec3 refl=vec3(0.);
        for(int i=0;i<9;++i){
          float t=float(i)-4.;
          vec2 offset=vec2(cos(3.4*t)*.00094*t,t*.0053)*(.58+roughness*1.13);
          refl+=min(texture2D(tDiffuse,clamp(q+offset,vec2(.001),vec2(.999))).rgb,vec3(7.))*(1./9.);
        }
        vec3 c=stone*(vec3(.102,.133,.21)+1.13*irradianceAt(vRoom+vec3(0,1,0)));
        c+=refl*mix(.075,.485,wet)*(.54+.52*fr)*(.68+stone.g*.8);
        c+=refl*max(0.,dot(r,vec2(.25,.8)))*.18;
        float range=length(vRoom-cameraPosition);
        c=mix(c,vec3(.037,.059,.097),smoothstep(74.,146.,range));
        c+=vec3(.077,.039,.022)*exp(-v.y*15.)*power*smoothstep(62.,172.,range);
        gl_FragColor=vec4(c,1.);
      }
    `
  }}
  const slab=new Reflector(new T.PlaneGeometry(1300,1300),options)
  slab.position.y=-.005;slab.rotation.x=-Math.PI/2;slab.name='WetStone'
  Object.assign(slab.material.uniforms,u,{slabs:{value:maps.pavingcolor},rough:{value:maps.pavingrough},normalTex:{value:maps.pavingnormal}})
  const render=slab.onBeforeRender
  let ticks=0,lastChapter=-1,lastPhase=-1,lastPower=-1,lastFov=0
  const last=new T.Vector3(0,-77,0),rot=new T.Quaternion()
  slab.onBeforeRender=function(r,s,c){
    if(lastChapter===u.chapter.value&&Math.abs(lastPhase-u.phase.value)<.048&&Math.abs(lastPower-u.power.value)<.04&&c.fov===lastFov&&c.position.distanceToSquared(last)<.00001&&c.quaternion.angleTo(rot)<.0001&&++ticks%7!==0)return
    lastPhase=u.phase.value;lastPower=u.power.value;lastChapter=u.chapter.value;lastFov=c.fov
    last.copy(c.position);rot.copy(c.quaternion)
    render.call(this,r,s,c)
  }
  return slab
}
export async function atmosphere(hdri,u){
  const moon=await tex('moon.jpg')
  hdri.wrapS=T.RepeatWrapping
  const mat=new T.ShaderMaterial({
    depthWrite:false,depthTest:true,side:T.BackSide,
    uniforms:{skyMap:{value:hdri},lunar:{value:moon},...u},
    vertexShader:`
      varying vec3 dir;
      void main(){
        dir=position;
        vec4 v=projectionMatrix*mat4(mat3(viewMatrix))*vec4(position,1.);
        gl_Position=v.xyww;
      }
    `,
    fragmentShader:`
      varying vec3 dir;
      uniform sampler2D skyMap;
      uniform sampler2D lunar;
      uniform float chapter;
      uniform float clock;
      uniform float power;
      const float PI=3.14159265;
      float hash(vec2 p){vec3 p3=fract(vec3(p.xyx)*.1031);p3+=dot(p3,p3.yzx+33.33);return fract((p3.x+p3.y)*p3.z);}
      float noise(vec2 p){
        vec2 a=floor(p),b=fract(p);b=b*b*(3.-2.*b);
        return mix(mix(hash(a),hash(a+vec2(1,0)),b.x),mix(hash(a+vec2(0,1)),hash(a+1.),b.x),b.y);
      }
      float fbm(vec2 p){
        float h=0.,a=.5;
        for(int i=0;i<6;i++){h+=a*noise(p);p=mat2(1.59,1.21,-1.21,1.59)*p+14.;a*=.5;}return h;
      }
      void main(){
        vec3 d=normalize(dir);
        vec2 v=vec2(atan(d.z,d.x)/(2.*PI)+.66,asin(clamp(d.y,-1.,1.))/PI+.5);
        vec3 sky=texture2D(skyMap,v).rgb;
        float h=max(.0,d.y);
        float li=dot(sky,vec3(.25,.58,.17));
        vec2 fp=vec2(v.x*25.,v.y*37.)+vec2(clock*.004,0.);
        float cloud=fbm(fp+fbm(fp*1.84)*.76);
        float ca=smoothstep(.39,.77,cloud);
        vec3 c=mix(vec3(.052,.117,.164),vec3(.0023,.0082,.034),min(1.,pow(h,.64)*1.57));
        c*=.51+.843*ca;
        c+=vec3(.011,.019,.031)*min(2.,li*.53);
        float moonX=chapter>3.5?.353:chapter>1.5&&chapter<2.5?-.379:-.201;
        vec3 md=normalize(vec3(moonX,.379,-1.));
        float dist=length(md-d);
        c+=vec3(.086,.184,.258)*exp(-dist*7.4)*(.3+ca);
        c+=vec3(.23,.274,.314)*exp(-dist*37.);
        vec2 stars=vec2(v.x*1740.,v.y*870.);
        float random=hash(floor(stars));
        float star=(1.-smoothstep(.0,.32,length(fract(stars)-.5)))*step(.977,random);
        c+=vec3(.51,.61,.74)*star*(1.-ca)*(.49+.36*sin(clock+random*286.))*smoothstep(.072,.45,h);
        float rad=.0275;
        if(dist<rad+.0009){
          vec3 X=normalize(cross(md,vec3(0,1,0)));
          vec3 Y=cross(X,md);
          vec2 q=vec2(dot(X,d),dot(Y,d))/rad;
          vec3 normal=vec3(q,sqrt(max(.0,1.-dot(q,q))));
          vec2 uv=vec2(.5+atan(normal.x,normal.z)/(2.*PI),.5+asin(clamp(normal.y,-1.,1.))/PI);
          vec3 moon=texture2D(lunar,uv).rgb;
          c=mix(c,vec3(1.34,1.301,1.21)*(.108+pow(moon.r,2.23)*3.651)*(1.-ca*.41),1.-smoothstep(rad-.00071,rad+.00041,dist));
        }
        c+=vec3(.135,.057,.024)*exp(-abs(h-.042)*11.)*power;
        float ridge=.012+.048*fbm(vec2(atan(d.x,d.z)*21.43,12.755));
        vec3 hills=vec3(.037,.059,.097)+vec3(.077,.039,.022)*power*exp(min(0.,d.y)*15.);
        c=mix(hills,c,smoothstep(ridge-.024,ridge+.009,d.y));
        gl_FragColor=vec4(c,1.);
      }
    `})
  const bg=new T.Mesh(new T.SphereGeometry(215,48,28),mat)
  bg.name='LunarSky';bg.renderOrder=-900;bg.frustumCulled=false
  return bg
}

