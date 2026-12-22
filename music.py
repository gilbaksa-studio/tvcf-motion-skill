"""형식별 배경음악. 전부 코드로 합성한다. compose(style, ctx)로 부른다."""
import numpy as np
from scipy.signal import butter,sosfilt
SR=44100
f=lambda m:440*2**((m-69)/12)
A=lambda d:np.arange(max(1,int(d*SR)))/SR
def flt(x,lo=None,hi=None,o=2):
    if lo and hi:s=butter(o,[lo,hi],'band',fs=SR,output='sos')
    elif lo:s=butter(o,lo,'high',fs=SR,output='sos')
    else:s=butter(o,hi,'low',fs=SR,output='sos')
    return sosfilt(s,x)
class C:
    def __init__(s,bus,T,scenes,bpm,seed=5):s.b=bus;s.T=T;s.sc=scenes;s.beat=60/bpm;s.r=np.random.default_rng(seed)
    def put(s,t,x,g=1,pan=0):
        i=max(0,int(t*SR));x=x[:max(0,len(s.b)-i)];s.b[i:i+len(x),0]+=x*g*np.cos((pan+1)*np.pi/4)*1.3;s.b[i:i+len(x),1]+=x*g*np.sin((pan+1)*np.pi/4)*1.3
    def rel(s,x,a=.004,r=.03):n=len(x);t=np.arange(n)/SR;return x*np.minimum(1,t/a)*np.minimum(1,(n/SR-t)/r)
    def pluck(s,m,d=.5,br=5000):t=A(d);w=2*np.pi*f(m)*t;return s.rel(sum(np.sin(k*w)/k*np.exp(-t*(4+k*3.2)) for k in range(1,9) if f(m)*k<br))
    def bell(s,m,d=1.8):t=A(d);w=2*np.pi*f(m)*t;return s.rel(np.sin(w)*np.exp(-t*2.6)+.35*np.sin(2.76*w)*np.exp(-t*7)+.15*np.sin(5.4*w)*np.exp(-t*14))
    def piano(s,m,d=3.):
        t=A(d);w=2*np.pi*f(m)*t;x=sum(a*np.sin(w*k*(1+.0004*k*k))*np.exp(-t*(.9+.75*k)) for k,a in((1,1),(2,.5),(3,.22),(4,.1),(5,.05)));return s.rel(x+.05*flt(s.r.normal(0,1,len(t)),200,1400)*np.exp(-t*60),.006,.3)
    def pad(s,ms,d,hi=1600,a=.5):
        t=A(d);x=0
        for m in ms:
            for de in(-.07,.06):x=x+2*((f(m+de)*t+s.r.random())%1)-1
        return s.rel(flt(x/len(ms),None,hi),min(a,d/3),min(.7,d/3))
    def sbass(s,m,d,hi=500):t=A(d);x=2*((f(m)*t)%1)-1;return s.rel(flt(x,None,hi)+.8*np.sin(2*np.pi*f(m)*t),.006,.04)
    def sub(s,m,d,k=2.5):t=A(d);return s.rel(np.sin(2*np.pi*f(m)*t)*np.exp(-t*k)+.2*np.sin(4*np.pi*f(m)*t)*np.exp(-t*k*3),.006,.04)
    def kick(s,g=1,t=0,pan=0):q=A(.32);s.put(t,np.sin(2*np.pi*(46*q+5.2*(1-np.exp(-q*32))))*np.exp(-q*10)+.25*np.exp(-q*300),g)
    def clap(s,t,g=1):
        for o,v in((0,.5),(.011,.6),(.022,1)):n=s.r.normal(0,1,int(.16*SR));q=np.arange(len(n))/SR;s.put(t+o,flt(n,900,5200)*np.exp(-q*30),g*v,.05)
    def snap(s,t,g=1):n=s.r.normal(0,1,int(.09*SR));q=np.arange(len(n))/SR;s.put(t,flt(n,1700,4200)*np.exp(-q*75)+.3*np.sin(2*np.pi*2300*q)*np.exp(-q*110),g,.2)
    def hat(s,t,g=1,op=0):n=s.r.normal(0,1,int((.22 if op else .05)*SR));q=np.arange(len(n))/SR;s.put(t,flt(n,7000)*np.exp(-q*(16 if op else 85)),g,-.2)
    def whistle(s,m,d,m0=None):t=A(d);fr=f(m)*(1+.012*np.sin(2*np.pi*5.5*t)*np.minimum(1,t*4));fr=fr*(2**((((m0 or m)-m)/12)*np.exp(-t*28)));return s.rel(np.sin(2*np.pi*np.cumsum(fr)/SR)+.04*flt(s.r.normal(0,1,len(t)),1500,5000),.03,.06)
    def bars(s,start=0,n=4):
        t=start;k=0
        while t<s.T-.4:yield k,t;t+=n*s.beat;k+=1
def duel(c):        # 두 악기가 주고받는 펑크
    b=c.beat;P=[(40,[59,64,67]),(40,[59,62,67]),(45,[60,64,69]),(47,[59,63,66])]
    for k,t in c.bars():
        r,ch=P[k%4]
        for q,m,l in((0,r,.4),(.75,r,.2),(1.5,r+12,.2),(2,r+7,.35),(2.75,r+10,.2),(3.5,r+12,.25)):c.put(t+q*b,c.sbass(m,l,700),.30)
        for q in(.5,1.25):[c.put(t+q*b,c.pluck(m+12,.3),.20,-.7) for m in ch]
        for q in(2.5,3.25):[c.put(t+q*b,c.bell(m+12,.5),.13,.7) for m in ch]
        for q in(0,1.75,2.5):c.kick(.62,t+q*b)
        for q in(1,3):c.clap(t+q*b,.26)
        for q in range(8):c.hat(t+q*b/2,.09 if q%2 else .05)
def drop(c):        # 광고용 하우스. 첫 장면은 비우고 컷에서 터진다
    b=c.beat;d0=c.sc[1]['t'];br=c.sc[-2]['t'];P=[(41,[60,65,68]),(37,[61,65,68]),(44,[60,63,68]),(39,[58,63,67])]
    c.put(0,c.pad([53,60,65,68],d0,900),.24);q=A(d0);n=c.r.normal(0,1,len(q));c.put(0,flt(n,2500)*(q/d0)**3,.16)
    for i in range(int(d0/b)):c.kick(.35,i*b)
    t=d0;k=0
    while t<c.T-.4:
        r,ch=P[(k//2)%4];q=k%4;c.kick(.85,t);c.put(t+b/2,c.sbass(r,b*.42,900),.36)
        if q%2:c.clap(t,.34)
        c.hat(t+b/2,.15,1);[c.hat(t+j*b/4,.045) for j in(1,3)]
        for o in((0,.75) if q%2==0 else(.5,)):[c.put(t+o*b,c.pluck(m+12,.28,9000),.16,(-.5,0,.5)[i]) for i,m in enumerate(ch)]
        t+=b;k+=1
def minimal(c):     # 점점 쌓이는 미니멀 테크
    b=c.beat;S=[57,64,69,72,76,72,69,64];i=0;t=0
    while t<c.T-.3:
        p=t/c.T;o=(0,0,-4,-2)[int(t/(4*b))%4];c.put(t,c.pluck(S[i%8]+o,.32,1500+5000*p),.13+.10*p,np.sin(i*.7)*.6)
        if i%4==0 and p>.12:c.kick(.45+.2*p,t)
        if i%4==2 and p>.3:c.hat(t,.10)
        if i%8==4 and p>.45:c.snap(t,.25)
        if i%16==0:c.put(t,c.sub(33+o,4*b*.95,.5),.34);c.put(t,c.pad([57+o,64+o,72+o],4*b,700+1600*p),.09)
        t+=b/4;i+=1
def sneaky(c):      # 뻔뻔한 피치카토 스윙과 핑거스냅
    b=c.beat;sw=lambda q:(int(q)+(.64 if q%1 else 0))*b;W_=[38,45,41,44,43,38,45,37];M=[(0,74),(.5,77),(1,81),(2,80),(2.5,77),(3.5,74)],[(0,72),(1,69),(1.5,72),(2.5,68),(3,69)]
    for k,t in c.bars():
        for q in range(4):c.put(t+sw(q),c.sub(W_[(k*4+q)%8]+(0 if q%2 else 0),b*.8,3.5),.55);c.put(t+sw(q),c.pluck(W_[(k*4+q)%8]+12,.18),.12)
        for q in(1,3):c.snap(t+sw(q),.55)
        for q,m in M[k%2]:c.put(t+sw(q),c.pluck(m,.22),.30,.25);c.put(t+sw(q),c.pluck(m-12,.2),.12,-.3)
        for q in(.5,1.5,2.5,3.5):c.hat(t+sw(q),.05)
def felt(c):        # 느린 피아노
    b=c.beat;P=[([41,57,60,64],[72,76,79]),([43,59,62,67],[74,71,67]),([40,55,59,64],[71,76,74]),([45,57,60,64],[72,69,64])]
    for k,t in c.bars():
        ch,m=P[k%4]
        for i,n in enumerate(ch):c.put(t+i*.05+i*b*.5*(i>0),c.piano(n,4),.24 if i else .34,-.3+.2*i)
        for i,n in enumerate(m):c.put(t+(1+i)*b+c.r.normal(0,.012),c.piano(n,3.4),.26,.25)
        c.put(t,c.pad([n+12 for n in ch[1:]],4*b+.8,900,1.2),.07)
def dread(c):       # 드론, 심장 소리, 어긋난 오르골
    t=A(c.T);x=flt((2*((36.7*t)%1)-1)+(2*((38.9*t)%1)-1)+.6*(2*((55.3*t)%1)-1),None,170);c.put(0,c.rel(x,1.5,.6),.42);n=flt(c.r.normal(0,1,len(t)),300,900)*(.3+.7*np.sin(2*np.pi*.17*t)**2);c.put(0,c.rel(n,1,.6),.05)
    a=c.sc[2]['t'];t0=.6;iv=1.1
    while t0<c.sc[3]['t']-.1:
        c.kick(.6,t0);c.kick(.36,t0+.2);t0+=iv;iv=max(.42,iv*.90)
    for i,m in enumerate([81,80,77,76,81,80,74,73]):
        q=1.0+i*.62
        if q<a-.2:c.put(q,c.bell(m+c.r.normal(0,.16),1.6),.13,.4*(-1)**i)
    e=c.sc[3]['t'];d=e-a;q=A(d);c.put(a,np.sin(2*np.pi*np.cumsum(180+900*(q/d)**2)/SR)*(q/d)**2*.5+flt(c.r.normal(0,1,len(q)),1500)*(q/d)**3*.5,.16)
    for m in(26,33,38):c.put(e+.12,c.sbass(m,3.0,420)*np.exp(-A(3.0)*.9),.40)
    for i,m in enumerate((81,80)):c.put(e+1.7+i*.7,c.bell(m-.15,1.8),.13,.3)
def bright(c):      # 밝고 가벼운 퓨처팝
    b=c.beat;P=[(41,[65,69,72,76]),(43,[67,71,74,79]),(45,[69,72,76,79]),(48,[67,72,76,79])]
    for k,t in c.bars():
        r,ch=P[k%4]
        for q in(0,.75,1.5,2.5,3.25):[c.put(t+q*b,c.pluck(m,.35,7000),.12,(-.6,-.2,.2,.6)[i]) for i,m in enumerate(ch)]
        for i,j in enumerate((3,1,2,3,2,1,3,2)):c.put(t+i*b/2,c.bell(ch[j]+12,.5),.06,.4*(-1)**i)
        for q in(0,1.5,2.5):c.kick(.55,t+q*b);c.put(t+q*b,c.sub(r-12 if r>43 else r,b*.9,3),.42)
        for q in(1,3):c.clap(t+q*b,.22)
        for q in range(8):c.hat(t+q*b/2,.08 if q%2 else .04)
def night(c):       # 밤 공기 같은 신스 패드
    b=c.beat
    for k,t in c.bars():
        ch=[[45,57,64,71,72],[41,57,64,69,72]][k%2];c.put(t,c.pad(ch[1:],4*b+.8,1100,.9),.22);c.put(t,c.sub(ch[0]-12,4*b,.4),.36)
        for i,m in enumerate((76,83,81,79,76,72)):c.put(t+i*b*.66+.2,c.bell(m,1.8),.07,.5*(-1)**i)
        for q in(0,2):c.kick(.30,t+q*b)
        c.snap(t+2*b,.12)
def comic(c):       # 우쿨렐레와 휘파람
    b=c.beat;P=[(48,[67,72,76]),(45,[69,72,76]),(41,[69,72,77]),(43,[67,71,74])];M=[(0,84,.4),(.5,88,.4),(1,91,.9),(2.5,88,.4),(3,86,.8)],[(0,84,.4),(.5,81,.4),(1,84,.9),(2,79,1.4)],[(0,81,.4),(.5,84,.4),(1,89,.9),(2.5,88,.4),(3,84,.8)],[(0,86,.7),(1,83,.7),(2,79,1.6)]
    for k,t in c.bars():
        r,ch=P[k%4]
        for q,v in((0,.7),(.5,.5),(1,1),(1.5,.5),(2,.7),(2.5,.5),(3,1),(3.5,.6)):[c.put(t+q*b+i*.010,c.pluck(m,.24,4500),.15*v,-.25) for i,m in enumerate(ch if q%1==0 else ch[::-1])]
        for q in(0,2):c.put(t+q*b,c.sub(r if q==0 else r-5,b*.9,3),.42)
        for q in(1,3):c.snap(t+q*b,.28)
        if k:
            for q,m,l in M[k%4]:c.put(t+q*b,c.whistle(m,l*b,m-2),.085,.25)
STYLES=dict(duel=duel,drop=drop,minimal=minimal,sneaky=sneaky,felt=felt,dread=dread,bright=bright,night=night,comic=comic)
