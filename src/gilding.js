// 夜色与近旁灯幕在窄金边、釉面和珠面上形成不同宽度的亮带。
export const glints=`
  vec3 festivalGlints(vec3 normal,vec3 eye,float rough,float metal,vec3 albedo,float lights) {
    vec3 r=normalize(reflect(-normalize(eye),normal)*mat3(viewMatrix));
    float clear=1.-smoothstep(.26,.56,rough);
    float stripe=pow(max(.0,dot(normalize(vec3(-.454,.791,.416)),r)),mix(7.,42.,clear));
    float warm=pow(max(.0,dot(normalize(vec3(.661,.367,.619)),r)),mix(14.,102.,clear));
    float thin=pow(max(.0,dot(normalize(vec3(-.217,-.512,.828)),r)),mix(29.,158.,clear));
    float bar=exp(-abs(r.y+.192+.129*r.x)*mix(9.,43.,clear))*smoothstep(-.421,.538,r.z);
    vec3 f=mix(vec3(.205),albedo,metal);
    vec3 sky=vec3(1.778,2.253,3.397)*stripe;
    vec3 court=vec3(5.807,3.628,1.538)*warm+vec3(3.52,2.009,.797)*bar+vec3(5.714,4.323,2.69)*thin;
    return f*(sky+court*lights)*(.089+.911*clear);
  }
`
