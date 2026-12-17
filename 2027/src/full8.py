import re,os,json,difflib,time,numpy as np,torch
txt=open("/home/claude/lilymellow-media/stories/story1.txt").read().replace("’","'")
items=[]  # (text, kind of pause after)
for b in txt.split("||"):
    ps=[p.strip() for p in b.split("\n") if p.strip()]
    for pi,p in enumerate(ps):
        ss=re.split(r"(?<=[.!?])\s+|(?<=[.!?]\")\s+",p); g=[]
        for s in ss:
            if g and (len(g[-1].split())<6 or len(s.split())<4) and len((g[-1]+" "+s).split())<=20: g[-1]+=" "+s
            else: g.append(s)
        for i,s in enumerate(g): items.append([s,"s" if i<len(g)-1 else ("p" if pi<len(ps)-1 else "b")])
FIX={40:"A soft, even rhythm.",41:"It is the kind of sound that does not ask anything of you.",79:"The wheels keep their rhythm, slow and even.",80:None,114:"The wheels go on turning, slow and even.",115:None,157:None,158:None,159:"Good night. Sleep well."}
for i,t in FIX.items(): items[i][0]=t
items=[x for x in items]
json.dump(items,open("s8/items.json","w"))
if __name__=="__main__":
    print(len(items),sum(len((i[0] or '').split()) for i in items),max(len((i[0] or '').split()) for i in items),flush=True)
    from chatterbox.tts import ChatterboxTTS
    from faster_whisper import WhisperModel
    import librosa
    m=ChatterboxTTS.from_pretrained(device="cpu"); W=WhisperModel("base.en",device="cpu",compute_type="int8")
    m.prepare_conditionals("r3.wav",exaggeration=.35)
    n=lambda t:re.findall(r"[a-z]+",t.lower().replace("'",""))
    cnt=0
    for i,(t,_) in enumerate(items):
        if cnt>=20: raise SystemExit
        if t is None or os.path.exists(f"s8/{i}.npy"): continue
        cnt+=1; best=(-1,None); s=time.time()
        for k in range(3):
            torch.manual_seed(21+k*100); w=m.generate(t,exaggeration=.35,cfg_weight=.3,temperature=.75).squeeze().numpy()
            h=" ".join(x.text for x in W.transcribe(librosa.resample(w,orig_sr=24000,target_sr=16000),beam_size=2)[0])
            a,b="".join(n(t)),"".join(n(h)); r=difflib.SequenceMatcher(None,a,b,autojunk=False).ratio(); wps=len(t.split())/(len(w)/24000)
            sc=r-(.2 if not 1.1<wps<4 else 0)
            if sc>best[0]: best=(sc,w,h)
            if sc>.94 or t.startswith("Da da"): break
        np.save(f"s8/{i}.npy",best[1]); print(i,k+1,round(best[0],2),round(len(best[1])/24000,1),round(time.time()-s),"" if best[0]>.94 else f"|{t}|{best[2]}",flush=True)
    print("DONE",flush=True)
