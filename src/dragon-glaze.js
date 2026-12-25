// 将矿彩投影到实际模型坐标，避免角杈和指缝上的 UV 拉伸。
// 物体固定在灯架，灯火和观者移动时，金星与漆面反射随角度显隐。
export const finishes={
  dragonJade:1,dragonSea:1,dragonLacquer:.92,dragonAntler:.86,litHorn:.65,dragonIvory:.46,dragonOchre:.77,dragonFoil:.67
}
export function lacquer(shader,atlas,intensity){
  shader.uniforms.groundPigment={value:atlas}
  shader.fragmentShader='uniform sampler2D groundPigment;\n'+shader.fragmentShader.replace('#include <normal_fragment_maps>',`
    #include <normal_fragment_maps>
    vec3 coordinates=vec3(vRoom.x,-vRoom.z,vRoom.y)*.744;
    vec3 axis=inverseTransformDirection(normal,viewMatrix);
    vec3 blend=pow(abs(vec3(axis.x,axis.z,axis.y)),vec3(6.));
    blend/=max(1.e-5,dot(blend,vec3(1.)));
    vec3 grain=texture2D(groundPigment,coordinates.yz).rgb*blend.x
              +texture2D(groundPigment,coordinates.xz).rgb*blend.y
              +texture2D(groundPigment,coordinates.xy).rgb*blend.z;
    float strength=${intensity.toFixed(3)};
    float flake=strength*smoothstep(.152,.68,grain.b);
    float variation=(grain.g-.512)*strength;
    diffuseColor.rgb*=1.+.797*variation;
    diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.911,.566,.219),.476*flake);
    metalnessFactor=mix(metalnessFactor,.695,flake);
    roughnessFactor=clamp(roughnessFactor-.173*flake+.253*variation-.028,.183,.746);
    vec3 r1=cross(-dFdy(vViewPosition),normal);
    vec3 r2=cross(normal,-dFdx(vViewPosition));
    float det=-dot(dFdx(vViewPosition),r1);
    float h=grain.r+.14*grain.g;
    vec3 slope=dFdx(h)*r1+dFdy(h)*r2;
    normal=normalize(normal-sign(det)*slope/max(abs(det),.00000021)*.00053*strength);
  `)
}
