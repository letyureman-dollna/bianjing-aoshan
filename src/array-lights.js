export const glowFade=`
  float lightDetail(float pixels,float depth) {
    return smoothstep(9.,17.,pixels)*(1.-smoothstep(10.,15.,depth));
  }
`
