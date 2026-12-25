// 三维水面共用的细波法线扰动。
export const waveField=`
  float wetHash(vec2 p){
    vec3 h=fract(p.xyx*vec3(.1081,.1099,.1137));
    h+=dot(h,h.zxy+19.19);
    return fract((h.x+h.y)*h.z);
  }
  float wetNoise(vec2 p){
    vec2 f=fract(p),a=floor(p);
    f=f*f*(3.-2.*f);
    return mix(mix(wetHash(a),wetHash(a+vec2(1,0)),f.x),
               mix(wetHash(a+vec2(0,1)),wetHash(a+1.),f.x),f.y);
  }
  vec2 wetSlope(vec2 p,float t){
    vec2 a=p*6.3+vec2(.53,-.844)*t;
    vec2 b=vec2(p.x*.731-p.y*.682,p.x*.682+p.y*.731)*14.7-t*vec2(.916,.54);
    vec2 c=p*vec2(34.6,28.1)+vec2(t*1.85,-2.06*t);
    vec2 k=vec2(wetNoise(a),wetNoise(a+vec2(7.,2.)))-.5;
    k+=.561*(vec2(wetNoise(b+1.08*k),wetNoise(b.yx+9.1-.97*k))-.5);
    k+=.256*(vec2(wetNoise(c+k),wetNoise(c.yx+2.*k))-.5);
    return k;
  }
`
