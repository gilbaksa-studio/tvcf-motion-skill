"""Music + effects, synthesised from the scene events. No outside audio, so no licence to check."""
import numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
SR=44100
def make(info,path,music=True):
    T=info['total'];N=int(T*SR);r=np.random.default_rng(4);mus=np.zeros((N+SR*3,2));fx=np.zeros((N+SR*3,2));f=lambda m:440*2**((m-69)/12)
    def put(b,t,x,g=1,pan=0):
        i=max(0,int(t*SR));x=x[:max(0,len(b)-i)];b[i:i+len(x),0]+=x*g*np.cos((pan+1)*np.pi/4)*1.3;b[i:i+len(x),1]+=x*g*np.sin((pan+1)*np.pi/4)*1.3
    def flt(x,lo,hi):return sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),x)
    A=lambda d:np.arange(int(d*SR))/SR
    def mal(m,d=.8,h=1):t=A(d);w=2*np.pi*f(m)*t;return(np.sin(w)*np.exp(-t*5.5)+.3*h*np.sin(4*w)*np.exp(-t*18)+.08*h*np.sin(10*w)*np.exp(-t*45))*np.minimum(1,t*500)*np.minimum(1,(d-t)*20)
    def bass(m,d):t=A(d);w=2*np.pi*f(m)*t;return(np.sin(w)+.3*np.sin(2*w)*np.exp(-t*5))*np.exp(-t*2.6)*np.minimum(1,t*150)*np.minimum(1,(d-t)*30)
    def keys(ms,d):
        t=A(d);x=0
        for m in ms:w=2*np.pi*f(m)*t;x=x+np.sin(w+.6*np.exp(-t*4)*np.sin(2*w))+.4*np.sin(w*1.003)
        return x/len(ms)*np.exp(-t*.9)*np.minimum(1,t*60)*np.minimum(1,(d-t)*8)
    noise=lambda d:r.normal(0,1,int(d*SR));beat=60/info['bpm'];bar=beat*4
    PR=[(48,[60,64,67,71]),(45,[60,64,67,69]),(41,[60,64,65,69]),(43,[59,62,67,69])];start=info['scenes'][1]['t'] if info['scenes'][0]['cut'] and len(info['scenes'])>1 else 0
    if music and info.get('music'):
        import music as mu
        if info['music'] not in mu.STYLES:raise SystemExit('없는 음악: '+info['music']+'. 가능: '+', '.join(mu.STYLES))
        mu.STYLES[info['music']](mu.C(mus,T,info['scenes'],info['bpm']))
    elif music:
        if start:put(mus,0,keys([60,64,67],start+.3),.16)
        k=0;t=start
        while t<T-.6:
            b,ch=PR[k%4];ln=min(bar,T-t+1.5);put(mus,t,keys(ch,ln),.20)
            for q,l in((0,1.5),(1.5,.5),(2.5,1)):
                if t+q*beat<T-1:put(mus,t+q*beat,bass(b-12 if b>45 else b,l*beat),.30)
            pat=[0,2,1,3,2,1,3,2] if k%2 else [0,1,2,3,1,2,3,1]
            for i,p in enumerate(pat):
                if t+i*beat/2<T-1 and not(k%4==3 and i>5):put(mus,t+i*beat/2,mal(ch[p]+12),.10+.04*(i%4==0),(-1)**i*.3)
            for i in range(8):
                if t+i*beat/2<T-1:h=noise(.05);put(mus,t+i*beat/2,flt(h,6000,14000)*np.exp(-np.arange(len(h))/SR*80),.05 if i%2 else .025,.2)
            for i in range(0,4,2):
                if t+i*beat<T-1:q=A(.22);put(mus,t+i*beat,np.sin(2*np.pi*(50*q+3.2*(1-np.exp(-q*35))))*np.exp(-q*16),.34)
            t+=bar;k+=1
    for t,k,g in info['events']:
        if t>T:continue
        pan=r.uniform(-.2,.2)
        if k=='key':n=noise(.03);q=np.arange(len(n))/SR;put(fx,t,flt(n,1400,5200)*np.exp(-q*190)+.12*np.sin(2*np.pi*r.uniform(300,380)*q)*np.exp(-q*120),.17*g,pan)
        elif k=='tick':q=A(.05);put(fx,t,np.sin(2*np.pi*1500*q)*np.exp(-q*130),.12*g,pan)
        elif k=='click':
            for o,v in((0,1),(.07,.6)):n=noise(.03);q=np.arange(len(n))/SR;put(fx,t+o,flt(n,900,6000)*np.exp(-q*220)+.5*np.sin(2*np.pi*420*q)*np.exp(-q*140),.5*g*v)
        elif k=='pop':q=A(.14);put(fx,t,np.sin(2*np.pi*(380*q+900*q*q*3))*np.exp(-q*32)*np.minimum(1,q*600),.36*g,pan)
        elif k=='snap':n=noise(.04);q=np.arange(len(n))/SR;put(fx,t,flt(n,1800,8000)*np.exp(-q*170)+.7*np.sin(2*np.pi*760*q)*np.exp(-q*90),.34*g,pan)
        elif k=='ding':put(fx,t,mal(88,.9)+.6*mal(95,.9),.13*g,.15)
        elif k=='chord':
            for i,m in enumerate((72,76,79,84)):put(fx,t+i*.035,mal(m,1.1),.12*g,(i-1.5)*.25)
        elif k=='whoosh':n=noise(.5);q=np.arange(len(n))/len(n);put(fx,t-.12,flt(n,500,4200)*np.sin(np.pi*q**.6)**3,.13*g)
        elif k=='boom':q=A(.5);put(fx,t,np.sin(2*np.pi*(44*q+4.5*(1-np.exp(-q*28))))*np.exp(-q*7),.62*g);n=noise(.12);q=np.arange(len(n))/SR;put(fx,t,flt(n,300,3500)*np.exp(-q*45),.20*g)
        elif k=='coin':
            for o,m in((0,95),(.055,100)):put(fx,t+o,mal(m,.4),.13*g,pan)
        elif k=='strike':n=noise(.24);q=np.arange(len(n))/len(n);put(fx,t,flt(n,1800,7500)*np.sin(np.pi*q**.7)**2,.26*g,pan)
        elif k=='air':n=noise(.6);q=np.arange(len(n))/len(n);put(fx,t,flt(n,700,2600)*np.sin(np.pi*q)**2,.045*g,pan)
        elif k=='notif':
            for o,m in((0,88),(.09,93)):put(fx,t+o,mal(m,.45),.19*g,pan)
        elif k=='send':q=A(.12);put(fx,t,np.sin(2*np.pi*(520*q+2600*q*q))*np.exp(-q*26)*np.minimum(1,q*500),.34*g,.25)
        elif k=='recv':q=A(.14);put(fx,t,np.sin(2*np.pi*(860*q-1500*q*q))*np.exp(-q*24)*np.minimum(1,q*500),.30*g,-.25)
        elif k=='reset':q=A(.45);put(fx,t,np.sin(2*np.pi*(900*q-850*q*q))*np.exp(-q*6)*np.minimum(1,q*200),.18*g)
    n=int(1.2*SR);q=np.arange(n)/SR;out=np.zeros((N,2))
    for c in(0,1):ir=flt(r.normal(0,1,n),300,6500)*np.exp(-q*5);ir/=np.sqrt((ir**2).sum());out[:,c]=mus[:N,c]*.85+fx[:N,c]+.16*fftconvolve(mus[:,c]+fx[:,c]*.6,ir)[:N]
    k=int(min(1.4,T/4)*SR);out[-k:]*=(np.linspace(1,0,k)**1.4)[:,None];out=np.tanh(out/max(1e-6,np.percentile(abs(out),99.8))*.9)*.8
    wavfile.write(path,SR,(out*32767).astype(np.int16))
