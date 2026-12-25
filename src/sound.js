// 观众开启音景时，实时合成弦声、绞水节拍与池畔水声。
export class Soundscape{
  constructor(){this.ctx=null;this.active=false;this.last=0}
  init(){
    const ac=this.ctx=new AudioContext()
    this.master=ac.createGain()
    this.master.gain.value=0
    this.master.connect(ac.destination)
    const reverb=ac.createConvolver(),n=Math.floor(ac.sampleRate*2.886)
    const response=ac.createBuffer(2,n,ac.sampleRate)
    for(let k=0;k<2;k++){
      const x=response.getChannelData(k)
      for(let i=0;i<n;i++)x[i]=(2*Math.random()-1)*Math.pow(1-i/n,3.22)*.41
    }
    reverb.buffer=response
    this.echo=ac.createGain();this.echo.gain.value=.439
    this.echo.connect(reverb).connect(this.master)
    const source=ac.createBufferSource()
    const water=ac.createBuffer(1,ac.sampleRate*3,ac.sampleRate)
    const wav=water.getChannelData(0)
    for(let i=0;i<wav.length;i++)wav[i]=Math.random()*2-1
    source.buffer=water;source.loop=true
    this.hiss=ac.createBiquadFilter();this.hiss.type='bandpass';this.hiss.frequency.value=1421;this.hiss.Q.value=.723
    this.flow=ac.createGain();this.flow.gain.value=0
    this.flowPan=ac.createStereoPanner?.()
    source.connect(this.hiss).connect(this.flow)
    if(this.flowPan)this.flow.connect(this.flowPan).connect(this.master)
    else this.flow.connect(this.master)
    source.start()
    this.wind=ac.createBiquadFilter();this.wind.type='lowpass';this.wind.frequency.value=215
    const windGain=ac.createGain();windGain.gain.value=.184
    source.connect(this.wind).connect(windGain).connect(this.master)
    this.next=ac.currentTime;this.nextWood=ac.currentTime;this.j=0
  }
  async switch(on){
    if(on&&!this.ctx)this.init()
    const c=this.ctx
    this.active=on
    if(!c)return
    if(on)await c.resume()
    this.master.gain.setTargetAtTime(on?.68:0,c.currentTime,.118)
    if(!on)setTimeout(()=>{if(!this.active)c.suspend()},710)
  }
  pluck(f,v,decay){
    const ac=this.ctx,t=ac.currentTime
    for(let [ratio,weight] of [[1,1],[2.004,.387],[2.99,.14],[4.056,.064],[6.146,.025]]){
      const osc=ac.createOscillator(),tone=ac.createGain()
      osc.frequency.setValueAtTime(f*ratio*1.012,t)
      osc.frequency.exponentialRampToValueAtTime(f*ratio,t+.094)
      tone.gain.setValueAtTime(0,t)
      tone.gain.linearRampToValueAtTime(v*weight,t+.011)
      tone.gain.exponentialRampToValueAtTime(.00001,t+decay/(.68+.27*ratio))
      osc.connect(tone);tone.connect(this.master);tone.connect(this.echo)
      osc.start(t);osc.stop(t+decay*1.13)
    }
  }
  foot(side,force){
    // 同一次落脚的皮底、石面和衣料三层衰减。频率依左右足略作变化。
    if(!this.active||!this.ctx)return
    const ac=this.ctx
    this.soles??=[0,1].map(i=>{
      const b=ac.createBuffer(1,Math.ceil(.192*ac.sampleRate),ac.sampleRate)
      const data=b.getChannelData(0)
      let slow=0,past=0
      for(let k=0;k<data.length;k++){
        const t=k/ac.sampleRate,r=Math.random()*2-1
        slow+=.114*(r-slow)
        const body=Math.sin(6.283*(t*(139+i*11)-197*t*t))*.46*Math.exp(-36*t)
        const gravel=(r-past)*.071*Math.exp(-41*t)+slow*1.72*Math.exp(-23*t)
        const brush=t>.047?(r*.021+slow*.24)*Math.exp(-32*(t-.047)):0
        data[k]=(body+gravel+brush)*(1-Math.exp(-360*t))
        past=r
      }
      return b
    })
    const src=ac.createBufferSource(),env=ac.createGain()
    src.buffer=this.soles[side];src.playbackRate.value=.976+Math.random()*.05
    env.gain.value=.047+.053*force
    src.connect(env)
    if(ac.createStereoPanner){
      const pan=ac.createStereoPanner()
      pan.pan.value=side?.24:-.24
      env.connect(pan).connect(this.master)
    }else env.connect(this.master)
    src.start()
  }
  tick(state,spec){
    if(!this.active||!this.ctx)return
    const t=this.ctx.currentTime
    let strength=[1,2,6].includes(state.index)?.068:.018,pan=0,rear=0
    if(state.walk&&state.id==='song'){
      const {x,z,yaw}=state.walk
      let level=0
      for(const fx of [-5.5,5.5]){
        const dx=fx-x,dz=15.12-z,r=Math.hypot(dx,dz)
        const q=1/(1+(r/5.9)**2)
        level+=q
        pan+=q*(Math.cos(yaw)*dx+Math.sin(yaw)*dz)/Math.max(.01,r)
      }
      pan=.92*pan/Math.max(.001,level)
      strength=.008+.114*level
      rear=1/(1+(Math.hypot(x,z+15.4)/6.5)**2)
    }
    if(this.flowPan)this.flowPan.pan.setTargetAtTime(pan,t,.083)
    const water=state.id==='song'&&state.play?(spec?.valve||0)*strength:.0
    this.flow.gain.setTargetAtTime(water,t,.14)
    this.hiss.frequency.setTargetAtTime(1564+137*Math.sin(t*1.312),t,.13)
    if(!state.play)return
    if(t>=this.next){
      const row=[[293.66,2.47],[440,.64],[493.883,1.59],[587.33,3.28],[220,1.17],[329.628,2.17],[440,4.66],[659.255,1.291],[587.33,.797],[493.883,3.456],[329.628,1.736],[293.66,4.391]]
      const [f,wait]=row[this.j%row.length]
      this.pluck(f,.086,3.44)
      if(this.j%4===0)this.pluck(146.83,.052,4.8)
      this.next=t+wait;this.j++
    }
    if(t>=this.nextWood&&(state.index===5||rear>.07)){
      this.pluck(123+8*Math.cos(t*4.5),.036*(state.walk?rear:1),.13)
      this.nextWood=t+.458/state.speed
    }
  }
}
