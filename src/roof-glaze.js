import {microRelief} from './lanterns.js'
import {glints} from './gilding.js'

// 垄与槽的接缝沿坡向错开。近看可辨釉层、搭接和口沿，远处淡出细纹。
export function roofGlaze(sh,barrel){
  sh.fragmentShader=microRelief+glints+sh.fragmentShader
    .replace('#include <map_fragment>',`
      vec2 uv=vMapUv;
      vec3 kiln=texture2D(map,uv*${barrel?'vec2(.47,.776)':'vec2(1.)'}).rgb;
      float closeFired=1.-smoothstep(16.,52.,length(vViewPosition));
      float relief=kiln.r;
      float value=1.+(kiln.g-.509)*.59*closeFired;
      ${barrel?`
        vec2 width=fwidth(uv);
        float aa=1.-smoothstep(.193,.617,max(width.x,width.y));
        vec2 tile=vec2(uv.x,-uv.y);
        float axis=abs(fract(tile.x)-.5);
        float roll=smoothstep(.256,.316,axis);
        float turn=tile.y+roll*.36;
        float overlap=fract(turn);
        float joint=1.-smoothstep(.0,.069+.58*width.y,min(overlap,1.-overlap));
        float lip=1.-smoothstep(.0,.081+.32*width.y,abs(overlap-.094));
        vec2 cell=floor(vec2(tile.x+roll*.5,turn));
        float batch=fract(sin(dot(cell,vec2(33.57,71.21)))*736.94);
        relief=(.248*(kiln.r-.5)+.627*lip-.815*joint+.746*(1.-overlap))*aa;
        float exposed=1.133-.231*overlap-.617*joint+.371*lip;
        value*=mix(1.,(.727+.519*roll)*exposed*(.912+.192*batch),aa);
      `:''}
      diffuseColor.rgb*=value;
    `).replace('#include <roughnessmap_fragment>',`
      float roughnessFactor=clamp(roughness+closeFired*((kiln.b-.5)*.267-.077*(value-1.)),.175,.63);
    `).replace('#include <normal_fragment_maps>',`
      normal=brushedNormal(-vViewPosition,normal,relief,${barrel?'.0112':'.00157'}*closeFired);
    `).replace('#include <lights_fragment_end>',`
      #include <lights_fragment_end>
      vec3 sheen=festivalGlints(normal,vViewPosition,roughnessFactor,metalnessFactor,diffuseColor.rgb,ambience(vRoom));
      reflectedLight.indirectSpecular+=sheen*(.057+.308*closeFired);
      reflectedLight.indirectDiffuse+=diffuseColor.rgb*vec3(.029,.078,.104);
    `)
}
