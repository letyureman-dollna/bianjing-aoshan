"""灯录的合成乐器与残响。每次录制有自己的乐谱、时钟、随机源和双声道混音台。"""
from types import SimpleNamespace
import math
import numpy as np
from scipy.signal import butter,sosfilt,oaconvolve

def stage(span,seed,rate=48000):
    n=round(span*rate)
    rng=np.random.default_rng(seed)
    out=np.zeros((n,2),np.float32)
    send=np.zeros_like(out)
    tau=2*np.pi
    sin=np.sin
    exp=np.exp
    def time(secs):
        return np.arange(round(rate*secs),dtype='float64')/rate
    def sm(t):
        v=np.clip(t,0,1)
        return v*v*(3-2*v)
    def freq(p):
        # D 宫五声，0 为 D4。可上下移八度。
        return 293.664768*2**(int(p)//5+[0,2,4,7,9][int(p)%5]/12)
    def filt(x,f,mode='bandpass',order=2):
        return sosfilt(butter(order,f,btype=mode,fs=rate,output='sos'),x)
    def noise(t,a,b):
        v=filt(rng.standard_normal(len(t)),[a,b])
        return v/(np.std(v)+1e-8)
    def mix(st,v,pan=0,room=.25):
        i=round(st*rate);m=min(len(v),n-i)
        if m<=0:return
        for ch in range(2):
            x=v[:m]*math.sqrt(.5+(.5 if ch else -.5)*pan)
            out[i:i+m,ch]+=x
            send[i:i+m,ch]+=x*room
    def bow(st,notes,vol=.038):
        # 两根极轻的持续弦音，保留换气空间
        for j,p in enumerate(notes):
            dur=p[1];t=time(dur)
            f=freq(p[0])
            mod=sin(tau*(4.42+.027*j)*t+.6)
            y=np.zeros_like(t)
            for k in range(3):
                ph=tau*f*(1+(.0034*(k-1)))*t+.1*mod+.037*sin(t*5.39+k)+rng.random()*tau
                y+=(sin(ph)+.309*sin(2*ph)+.18*sin(3*ph)+.084*sin(4*ph)+.065*sin(5*ph))
            e=sm(t/min(.82,dur*.3))*sm((dur-t)/min(1.34,dur*.45))*(.88+.09*sin(3*t+j)+.03*sin(t*6.24))
            mix(st+.06*j,e*y*vol*.58,(-1)**j*.39,.52)
    def silk(st,p,v=.1,pan=-.21,life=1.,bend=0):
        t=time(4.4*life)
        f=freq(p)*rng.uniform(.9993,1.0007)
        # 单弦模态。拨弦点限定泛音，微小非谐性在尾音产生拍频
        hit=rng.uniform(.17,.238)
        pitch=t+.00054*(1-exp(-t*33))
        if bend:
            pitch=pitch+(2**(bend/12)-1)*np.cumsum(sm((t-.19)/.247)*sm((1.04-t)/.47))/rate
        y=0
        for i in range(1,13):
            ratio=i*np.sqrt(1+i*i*.000064)
            g=sin(i*hit*np.pi)/i**1.19
            env=exp(-t*(1.22+.51*i+.032*i*i)/life)
            y+=env*g*(sin(tau*f*ratio*pitch)+.27*sin(tau*(f*ratio*1.00127+.336)*pitch))
        body=noise(t,447,3900)*exp(-t*96)*.094
        env=(1-exp(-t*812))*sm((t[-1]-t)/.23)
        mix(st,v*env*(y+body),pan,.38)
    def flute(st,p,dur,v=.06,pan=.23):
        t=time(dur)
        phase=tau*freq(p)*(t-.0021*(1-exp(-t*22)))+.19*sm((t-.21)/.42)*sin(tau*5.38*t)
        env=sm(t/.118)*sm((dur-t)/.262)*(.9+.062*sin(t*12.8+.24)+.046*sin(t*27.4))
        tone=sin(phase)+.34*sin(phase*2+.25)+.144*sin(phase*3+.41)+.054*sin(phase*4)
        air=noise(t,902,4634)*(.027+.072*exp(-t*8))
        mix(st,v*env*(tone+air),pan,.637)
    def bell(st,p,v=.084,pan=.31,length=5.39):
        t=time(length)
        f=freq(p)
        y=0
        for r,g,l in [(1,.806,1.75),(2.01,.312,1.969),(2.772,.139,.746),(4.08,.086,.46),(5.43,.055,.296),(6.923,.044,.165)]:
            y+=g*(sin(tau*f*r*t)+.366*sin(tau*(f*r+.527)*t))*exp(-t/l)
        mix(st,v*y*(1-exp(-t*299))*sm((length-t)/.71),pan,.68)
    def drum(st,v=.17,f=61,pan=0):
        t=time(1.81)
        ph=tau*f*(t+.024*(1-exp(-t*22)))
        y=exp(-t*3.1)*sin(ph)+.317*exp(-t*6)*sin(1.55*ph)+.17*exp(-t*15)*sin(2.34*ph)
        atk=noise(t,154,1554)*.227*exp(-t*34)
        mix(st,v*(y+atk)*sm(t/.0033)*sm((1.81-t)/.22),pan,.45)
    def wood(st,v=.062,f=262,pan=0):
        t=time(.167)
        y=sin(tau*f*t)+.64*sin(tau*f*2.617*t)+.28*sin(tau*f*4.94*t)+.57*noise(t,621,3610)*exp(-t*73)
        mix(st,v*y*exp(-t*38)*sm(t/.0016)*sm((.167-t)/.026),pan,.24)
    def wind(st,dur,v,band,pan,crest=.52):
        t=time(dur)
        x=noise(t,*band)
        x*=sm(t/(dur*crest))*sm((dur-t)/(dur*(1-crest)))
        mix(st,x*v,pan,.185)
    def water(st,dur,v=.012,pan=0,edge=.29):
        for side in [-1,1]:
            t=time(dur)
            x=.65*noise(t,368,1692)+.44*noise(t,1607,5698)+.6*noise(t,132,413)
            e=sm(t/edge)*sm((dur-t)/(.43+edge))
            x*=e*(.9+.093*sin(6*t)+.145*sin(t*11.46+side)+.062*sin(37*t))
            mix(st,v*x,pan+side*.386,.156)
            for k in range(round(dur*6)):
                at=dur*rng.uniform(.025,.96)
                f=rng.uniform(446,1577)
                g=rng.uniform(.24,1.01)
                t=time(.092)
                y=sin(tau*f*(t+4.857*t*t))*sm(t/.003)*exp(-t*73)
                mix(st+at,v*.87*g*y*e[int(at*rate)],rng.uniform(-.7,.7),.135)
    def roll(st,seq,amp=.098,pan=-.22):
        for n,x in enumerate(seq):
            dt,p,*args=x
            v,life,bend=(args+[1,1,0][len(args):])[:3]
            silk(st+dt,p,amp*v,pan+.063*sin(n*2.43),life,bend)

    def master():
        nonlocal out
        # 双声道卷积。早期反射留出拨弦的起音，尾音先衰减高频。
        ir_t=time(3.96)
        for ch in (0,1):
            impulse=(noise(ir_t,108,3353)*exp(-ir_t*2.93)+.38*noise(ir_t,464,7204)*exp(-ir_t*5.7))
            impulse*=sm((ir_t-.032)/.127)
            impulse=impulse/np.linalg.norm(impulse)*.774
            for lag,gain in [(0.041,.334),(.092,.23),(.171,-.178),(.226,.132),(.329,.096)]:
                impulse[round(rate*(lag+rng.uniform(-.009,.01)))]+=gain
            dry=.75*send[:,ch]+.25*send[:,1-ch]
            wet=oaconvolve(dry,impulse.astype('float32'))[:n]
            out[:,ch]=filt(out[:,ch]+wet,33,'highpass')
        # 母线软限幅，压下极短瞬态。响度与峰值另由 FFmpeg 复测。
        out=.778*np.tanh(out*2.06)
        out*=sm(np.arange(n)/(rate*.75))[:,None]
        out*=sm(np.arange(n)[::-1]/(rate*2.128))[:,None]
        out*=.812/np.abs(out).max()
        return out
    return SimpleNamespace(master=master,rng=rng,
        time=time,sm=sm,freq=freq,filt=filt,noise=noise,
        mix=mix,bow=bow,silk=silk,flute=flute,bell=bell,
        drum=drum,wood=wood,wind=wind,water=water,roll=roll)
