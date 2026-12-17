"""Lily Mellow hour-long sounds. Usage: sounds.py <name> <seconds> <out.wav>. Generated, never looped."""
import sys,numpy as np,soundfile as sf
from scipy import signal as S
SR=44100; name,dur,out=sys.argv[1],int(sys.argv[2]),sys.argv[3]
rng=np.random.default_rng(abs(sum(ord(c)*31**i for i,c in enumerate(name)))%2**32)
_c={}
def flt(x,f,kind,o=2):
    k=(str(f),kind,o)
    if k not in _c:_c[k]=S.butter(o,f,kind,fs=SR,output="sos")
    return S.sosfilt(_c[k],x,axis=-1)
wn=lambda n,c=2:rng.standard_normal((c,n)).astype("float32")
norm=lambda x:x/(np.sqrt((x**2).mean())+1e-9)
def colored(n,slope,lo,hi,corr=.35):
    m=S.next_fast_len(n) if hasattr(S,"next_fast_len") else n
    X=np.fft.rfft(wn(n,3)); f=np.fft.rfftfreq(n,1/SR); g=np.where(f>0,(np.maximum(f,1)/1000.)**(-slope/2),0)*(1/(1+(lo/np.maximum(f,1))**4))*(1/(1+(f/hi)**4))
    x=np.fft.irfft(X*g,n); return norm(np.stack([x[0]*np.sqrt(1-corr)+x[2]*np.sqrt(corr),x[1]*np.sqrt(1-corr)+x[2]*np.sqrt(corr)]))
class Walk:
    """smooth slow curves, continuous over the whole hour"""
    def __init__(s,lo,hi,period):
        n=int(dur/period)+8; s.p=period; y=rng.uniform(0,1,n); s.v=lo+(hi-lo)*y
    def __call__(s,t0,n):
        t=(t0+np.arange(0,n,441)/SR)/s.p; i=t.astype(int); u=t-i; u=u*u*(3-2*u); c=s.v[i]*(1-u)+s.v[i+1]*u
        return np.interp(np.arange(n),np.arange(0,n,441),c)
def events(n,rate,kernels,sig,panw=.8,env=None):
    out=np.zeros((2,n)); 
    for K in kernels:
        k=rng.poisson(rate/len(kernels)*n/SR); p=rng.integers(0,n,k); a=np.minimum(rng.lognormal(0,sig,k),5)*rng.choice([-1,1],k)
        if env is not None: a=a*env[p]
        pan=rng.uniform(-panw,panw,k); tr=np.zeros((2,n)); np.add.at(tr[0],p,a*np.sqrt((1-pan)/2)); np.add.at(tr[1],p,a*np.sqrt((1+pan)/2))
        out+=S.oaconvolve(tr,np.stack([K,K]),axes=-1)[:,:n]
    return out
def tick(f,ms,noise=0):
    t=np.arange(int(SR*ms*.006))/SR; e=np.exp(-t/(ms/1000))*(1-np.exp(-t/.0003)); x=np.sin(2*np.pi*f*t)*(1-noise)+rng.standard_normal(len(t))*noise; return x*e
G=[tick(f,m,.45) for f,m in ((1500,3),(2100,2.2),(2700,1.8),(3400,1.4),(1150,4))]
D=[tick(f,m,.2) for f,m in ((420,14),(560,11),(690,9))]
C=[tick(f,m,.85) for f,m in ((900,5),(1600,2.5),(2400,1.6),(3600,1),(600,9))]
W1,W2,W3,W4,W5=(Walk(a,b,p) for a,b,p in ((.75,1.15,23),(.15,1,11),(.1,1,17),(.1,1,13),(.35,1,31)))
B2=Walk(.5,1.3,3.7)
def cabinrain(t0,n):
    g=W1(t0,n); x=norm(flt(colored(n,.9,250,7500),5200,"low",1))*.9*g
    x+=norm(events(n,240,G,.8))*.42*g+norm(events(n,2.2,D,.5))*.16
    return x+colored(n,2,35,160)*.28*W2(t0,n)
def brown(t0,n): return colored(n,2.05,32,900,.55)
def fire(t0,n):
    c=W2(t0,n)**2+.25; x=colored(n,1.5,70,700,.6)*(.6+.3*B2(t0,n))*.6+colored(n,.6,900,6500)*.09*W5(t0,n)
    k=norm(events(n,9,C,.8,.5,c))*.24+norm(events(n,.35,[tick(380,22,.7),tick(700,13,.8)],.7,.4))*.10
    return x+flt(1.7*np.tanh(k/1.7),6000,"low",1)
def snow(t0,n):
    x=colored(n,1.7,40,260,.5)*.5*W5(t0,n)
    for f,w,q in ((260,W2,.9),(420,W3,.8),(680,W4,.55),(1050,W5,.26)):
        b=S.butter(2,[f*.8,f*1.25],"band",fs=SR,output="sos"); x+=norm(S.sosfilt(b,wn(n),axis=-1))*q*w(t0,n)**1.5*.75
    return x+colored(n,.5,1800,6000)*.035*W3(t0,n)
def shhrain(t0,n):
    r=colored(n,1.0,250,5000)*.42+norm(events(n,70,G,.7))*.07
    t=(t0+np.arange(n)/SR)%2.4; e=np.where(t<.35,np.sin(t/.35*np.pi/2)**2,np.where(t<1.05,1,np.where(t<1.75,np.cos((t-1.05)/.7*np.pi/2)**2,0)))
    sh=flt(colored(n,.8,900,4200,.85),3600,"low",2); return r+norm(sh)*e*.95
F=dict(cabinrain=cabinrain,brown=brown,fire=fire,snow=snow,shhrain=shhrain)[name]
CH,OV=60,3; w=sf.SoundFile(out,"w",SR,2,"PCM_16"); tail=None; t0=0
win=np.sin(np.linspace(0,np.pi/2,OV*SR))
coh=name=="shhrain"
while t0<dur:
    L=min(CH,dur-t0); n=(L+OV)*SR; pre=SR
    x=F(max(t0-1,0),n+pre)[:,pre:] if t0 else F(0,n)
    if tail is not None: x[:,:OV*SR]=x[:,:OV*SR]*win+tail*win[::-1]
    tail=x[:,L*SR:].copy(); y=x[:,:L*SR]*.11
    t=t0+np.arange(L*SR)/SR; f0=dur-300 if dur>600 else dur-5; g=np.clip(t/4,0,1)
    u=np.clip((t-f0)/(dur-f0),0,1); g*=np.cos(u*np.pi/2)**2
    w.write(np.tanh((y*g).T/.9)*.9); t0+=L
w.close()
