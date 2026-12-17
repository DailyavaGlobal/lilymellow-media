import json,re,subprocess,numpy as np,soundfile as sf
src=open("/tmp/k/fin2.py").read().split("L=lambda")[0]; exec(src)
it=json.load(open("s8/items.json")); rng=np.random.default_rng(4); z=lambda t:np.zeros(int(t*SR))
o=[z(2.5)]; miss=[]
def trim(x):
    h=240; e=np.array([np.sqrt((x[i:i+h]**2).mean()) for i in range(0,len(x)-h,h)]); k=np.where(e>e.max()*.02)[0]
    a,b=max(k[0]*h-1200,0),min((k[-1]+1)*h+3600,len(x)); y=x[a:b].copy(); n=480; y[:n]*=np.linspace(0,1,n); y[-2400:]*=np.linspace(1,0,2400); return y
for i,(t,k) in enumerate(it):
    if t is None: continue
    x=np.load(f"s8/{i}.npy").astype("float32"); x=trim(x); r=np.sqrt((x[np.abs(x)>.01]**2).mean()); x=x*(.08/r)
    nxt=it[i+1][0] if i+1<len(it) else ""
    o+=[extend(x)[0],z({"s":1.15,"p":1.9,"b":3.2}[k]*rng.uniform(.9,1.12))]
x=np.concatenate(o); sf.write("story8.wav",x,SR); print(round(len(x)/SR/60,2),"min")
