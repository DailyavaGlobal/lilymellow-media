"""Lily Mellow generated music. Usage: music.py <piano|deepblue|musicbox> <seconds> <out.wav>. Original compositions; piano and music box use FluidR3 (MIT)."""
import sys,subprocess,numpy as np,soundfile as sf
from scipy import signal as S
name,dur,out=sys.argv[1],int(sys.argv[2]),sys.argv[3]; SR=44100; rng=np.random.default_rng(2027)
def render(notes,prog,rev=(.85,.3,1.0,.55)):
    import mido
    ev=[]
    for t,d,p,v in notes: ev+=[(t,1,int(p),int(np.clip(v,1,110))),(t+d,0,int(p),0)]
    ev.sort(); m=mido.MidiFile(ticks_per_beat=1000); tr=mido.MidiTrack(); m.tracks.append(tr); tr.append(mido.MetaMessage("set_tempo",tempo=1000000)); tr.append(mido.Message("program_change",program=prog)); last=0
    for t,on,p,v in ev: k=round(t*1000); tr.append(mido.Message("note_on" if on else "note_off",note=p,velocity=v,time=max(k-last,0))); last=max(k,last)
    m.save(out+".mid")
    subprocess.run(["fluidsynth","-ni","-g","0.6","-r",str(SR),"-o","synth.reverb.active=1","-o",f"synth.reverb.room-size={rev[0]}","-o",f"synth.reverb.damp={rev[1]}","-o",f"synth.reverb.width={rev[2]}","-o",f"synth.reverb.level={rev[3]}","-o","synth.chorus.active=0","-F",out+".raw.wav","/usr/share/sounds/sf2/FluidR3_GM.sf2",out+".mid"],check=True,capture_output=True)
    return out+".raw.wav"
def finish(src,lo=None,hp=40):
    """stream from disk in 30 s blocks so an hour fits in little memory; peak-normalised in a second pass"""
    f=[S.butter(2,hp,"high",fs=SR,output="sos")]+([S.butter(1,lo,"low",fs=SR,output="sos")] if lo else []); z=[np.zeros((q.shape[0],2,2)) for q in f]
    n=dur*SR; pk=0; p=0; tmp=out+".tmp.wav"; a=dur-300 if dur>600 else dur-5
    with sf.SoundFile(src) as r, sf.SoundFile(tmp,"w",SR,2,"FLOAT") as w:
        while p<n:
            m=min(30*SR,n-p); x=r.read(m,dtype="float32",always_2d=True); x=np.pad(x,((0,m-len(x)),(0,0)))
            for i,q in enumerate(f): x,z[i]=S.sosfilt(q,x,axis=0,zi=z[i])
            t=(p+np.arange(m))/SR; x=x*(np.clip(t/3,0,1)*np.cos(np.clip((t-a)/(dur-a),0,1)*np.pi/2)**2)[:,None]
            pk=max(pk,abs(x).max()); w.write(x.astype("float32")); p+=m
    with sf.SoundFile(tmp) as r, sf.SoundFile(out,"w",SR,2,"PCM_16") as w:
        for x in r.blocks(30*SR,dtype="float32"): w.write(x/pk*.8)
    import os; os.remove(tmp); os.remove(src)
def tones(root,quality): return [root+i for i in quality]
if name=="piano":
    # D major, about 46 bpm, 4/4. Sections of 8 bars, each with its own progression and a motif that is varied.
    MAJ9=(0,7,14,16,23); MIN9=(0,7,14,15,22); ADD9=(0,7,12,14,16); MIN7=(0,7,10,15,19)
    P=[[(38,MAJ9),(47,MIN7),(43,ADD9),(45,ADD9)],[(43,MAJ9),(38,ADD9),(40,MIN9),(45,ADD9)],[(47,MIN7),(43,MAJ9),(38,MAJ9),(42,MIN7)],[(40,MIN9),(43,ADD9),(47,MIN7),(45,ADD9)],[(38,ADD9),(42,MIN7),(43,MAJ9),(43,ADD9)]]
    SC=[62,64,66,69,71,74,76,78,81,83]; N=[];t=2.0; beat=60/46; prev=-1; pos=4
    while t<dur:
        k=rng.choice([i for i in range(5) if i!=prev]); prev=k; mot=[(b,int(s)) for b,s in zip(sorted(rng.choice([0,1,1.5,2,3],3,replace=False)),rng.integers(-2,3,3))]; dens=rng.uniform(.45,.95); octv=rng.choice([0,0,12])
        for bar in range(8):
            r,q=P[k][(bar//2)%4]; tn=tones(r,q); T=t; hum=lambda:rng.normal(0,.018)
            N.append((max(T+hum(),0),beat*7.6 if bar%2==0 else beat*3.6,tn[0],30+rng.integers(-3,4)))
            for j,b in enumerate((.5,1.5,2.5) if bar%2==0 else (1,2.5)):
                N.append((T+b*beat+hum(),beat*(4-b)+.8,tn[1+(j+bar)%4],24+rng.integers(-4,4)))
            if rng.random()<dens:
                for b,s in mot:
                    pos=int(np.clip(pos+s,0,9)); p=SC[pos]
                    while (p-r)%12 in (1,): pos=max(pos-1,0); p=SC[pos]
                    N.append((T+b*beat+hum()+.01,beat*rng.uniform(1.8,3.2),p+(octv if p<74 else 0),37+rng.integers(-5,6)))
            t+=4*beat*(1+rng.normal(0,.008))
        t+=beat*rng.choice([2,4])
    x=render(N,0); finish(x,2600)
elif name=="musicbox":
    # original 3/4 lullaby in F, 63 bpm, form A A' B A, transposed and thinned from round to round
    A=[(0,72,2),(2,69,1),(3,70,2),(5,67,1),(6,69,1.5),(7.5,70,.5),(8,72,1),(9,65,3),(12,74,2),(14,72,1),(15,70,2),(17,69,1),(18,67,1),(19,69,1),(20,70,1),(21,67,3)]
    A2=A[:12]+[(18,67,1),(19,70,1),(20,64,1),(21,65,3)]
    B=[(0,77,2),(2,76,1),(3,74,3),(6,74,2),(8,72,1),(9,69,3),(12,70,2),(14,69,1),(15,67,2),(17,65,1),(18,67,1),(19,69,1),(20,71,1),(21,72,3)]
    cA=[53,46,53,53,58,53,48,48]; cA2=[53,46,53,53,58,53,48,53]; cB=[50,58,58,53,55,50,55,48]; q={53:(0,4,7),46:(0,4,7),58:(0,4,7),48:(0,4,7),50:(0,3,7),55:(0,3,7)}
    N=[];t=2.0;beat=60/63; rd=0
    while t<dur:
        tr=int(rng.choice([0,0,-2,-4,2])); oc=12 if rd%3==1 else 0
        for mel,ch in ((A,cA),(A2,cA2),(B,cB),(A2,cA2)):
            for b,p,d in mel:
                if rd%3==2 and d<1 : continue
                N.append((t+b*beat+rng.normal(0,.012),d*beat+1.5,p+tr+12*(oc>0),46+rng.integers(-5,6)))
            for i,c in enumerate(ch):
                r=c+12; a=q[c]
                for j in range(3):
                    if j and rng.random()<.22: continue
                    N.append((t+(i*3+j)*beat+rng.normal(0,.012),beat*2,r+a[j]+tr,(34 if j else 38)+rng.integers(-4,4)))
            t+=24*beat
        t+=beat*6; rd+=1
    x=render(N,10,(.8,.4,1,.5)); finish(x,4200,120)
else:
    # deep blue: long overlapping chords, no melody, additive with slow beating
    CH=[(36,43,50,55,62),(33,45,52,55,64),(41,48,52,57,67),(38,45,53,60,65),(34,46,53,57,62),(31,43,50,58,62)]
    SEG,OV=300,8; prev=-1; src=out+".raw.wav"; w=sf.SoundFile(src,"w",SR,2,"FLOAT"); tail=None
    ir=rng.standard_normal((int(SR*5),2))*np.exp(-np.arange(int(SR*5))/SR*1.25)[:,None]; ir=S.sosfilt(S.butter(2,[120,1800],"band",fs=SR,output="sos"),ir,axis=0); ir=(ir/np.sqrt((ir**2).sum(0))).astype("float32")
    for sg in range(0,dur,SEG):
        n=(SEG+OV)*SR; x=np.zeros((n,2),"float32"); t0=-12.
        while t0<SEG+OV:
            i=int(rng.choice([j for j in range(6) if j!=prev])); prev=i; L=float(rng.uniform(26,34)); N0=int(L*SR); t=np.arange(N0)/SR; e=np.sin(np.pi*np.clip(t/L,0,1))**1.3; a=int(t0*SR); s0=max(0,-a); m2=min(n-max(a,0),N0-s0)
            for v,m in enumerate(CH[i]):
                f=440*2**((m-69)/12); pan=rng.uniform(.25,.75)
                for det in (-.0012,.0009):
                    y=np.zeros(N0,"float32")
                    for h,q in ((1,1),(2,.34),(3,.14),(4,.05)):
                        if f*h<1400: y+=(q*np.sin(2*np.pi*f*h*(1+det)*t+rng.uniform(0,6.28))*(1+.25*np.sin(2*np.pi*rng.uniform(.03,.09)*t+rng.uniform(0,6.28)))).astype("float32")
                    y*=(e*(.9 if v==0 else .62)*(200/max(f,110))**.25).astype("float32"); y=y[s0:s0+m2]
                    x[max(a,0):max(a,0)+m2,0]+=y*np.float32(np.sqrt(1-pan)); x[max(a,0):max(a,0)+m2,1]+=y*np.float32(np.sqrt(pan)); pan=1-pan
            t0+=L*.55
        for c in (0,1): x[:,c]+=.45*S.oaconvolve(x[:,c],ir[:,c])[:n]
        g=np.sin(np.linspace(0,np.pi/2,OV*SR))[:,None].astype("float32")
        if tail is not None: x[:OV*SR]=x[:OV*SR]*g+tail*g[::-1]
        tail=x[SEG*SR:].copy(); w.write(x[:SEG*SR])
    w.close(); finish(src,1800,35)
