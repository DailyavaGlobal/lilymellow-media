import numpy as np,soundfile as sf,subprocess,re
WC=75; SR=24000; R="/home/claude/lilymellow-media/v2/lilymellow_rain_1h.mp4"; W=72
def pauses(x,lo=.16):
    h=int(.02*SR); e=np.array([np.sqrt((x[i:i+h]**2).mean()) for i in range(0,len(x)-h,h)]); q=e<e.max()*.035
    r=[];i=0
    while i<len(q):
        if q[i]:
            j=i
            while j<len(q) and q[j]: j+=1
            if (j-i)*.02>=lo and i>0 and j<len(q): r.append((i,j,e))
            i=j
        else: i+=1
    return r,h
def extend(x):
    r,h=pauses(x); out=[];last=0
    for i,j,e in r:
        d=(j-i)*.02; add=min(max(1.3-d,0),.8) if d>=.3 else .22
        k=(i+int(np.argmin(e[i:j])))*h; n=int(add*SR); out+=[x[last:k],np.zeros(n)]; last=k
    return np.concatenate(out+[x[last:]]),[round((j-i)*.02,2) for i,j,_ in r]

L=lambda g,r: [np.load(f"{g}{i}.npy").astype("float32") for i in r]
def mix(n,o):
    x=np.concatenate(o); d=len(x)/SR+2; sf.write("a.wav",x,SR)
    s=subprocess.run(["ffmpeg","-i","a.wav","-af","ebur128","-f","null","-"],capture_output=True,text=True).stderr; l=float(re.findall(r"I:\s+(-?[\d.]+) LUFS",s)[-1])
    subprocess.run(["ffmpeg","-y","-loglevel","error","-i","a.wav","-ss","60","-t",str(d),"-i",R,"-filter_complex",f"[0:a]volume={-19-l}dB,alimiter=limit=0.8:level=0,aresample=48000,apad=whole_dur={d}[v];[1:a]volume=-13dB,aresample=48000[r];[v][r]amix=inputs=2:normalize=0,afade=t=out:st={d-2}:d=2","-b:a","192k",n+".mp3"],check=True)
    print(n,round(d),"s",round(78/(len(x)/SR-1)*60),"wpm")
z=lambda t:np.zeros(int(t*SR))
o=[z(1)]
for x in L("H",(1,2,3)): o+=[extend(x)[0],z(1.5)]
mix("Nieuwe stem 7",o)
o=[z(1)]
for x,p in zip(L("c",range(6)),(1.2,1.9,1.2,1.9,1.1,1.5)): o+=[extend(x)[0],z(p)]
mix("Nieuwe stem 8",o)
o=[z(1)]
for x in L("V",(1,2,3)): o+=[x,z(1.2)]
mix("Nieuwe stem 9",o)
