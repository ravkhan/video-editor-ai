import json,subprocess,sys,numpy as np,re
m=sys.argv[1]
d=json.load(open(f"{m}.stt.json" if m!="s0new" else "s0new.stt.json"))
subprocess.run(["ffmpeg","-v","error","-y","-i",f"{m}.mp3","-ac","1","-ar","16000","-f","s16le",f"{m}.raw"])
x=np.fromfile(f"{m}.raw",dtype=np.int16).astype(float)/32768
sr=16000
def f0(seg):
    # autocorrelation pitch 70-300 Hz
    seg=seg-seg.mean()
    if len(seg)<400: return 0
    ac=np.correlate(seg,seg,'full')[len(seg)-1:]
    lo,hi=sr//300,sr//70
    k=np.argmax(ac[lo:hi])+lo
    return sr/k if ac[k]>0.3*ac[0] else 0
for w in d["words"]:
    if w["type"]!="word": continue
    t=w["text"].lower().strip(".,!?«»")
    if not re.match(r"(садак|медин)",t): continue
    a,b=int((w["start"]-0.03)*sr),int((w["end"]+0.03)*sr)
    s=x[a:b]
    hop=160;win=400
    env=np.array([np.sqrt(np.mean(s[i:i+win]**2)) for i in range(0,len(s)-win,hop)])
    env=np.convolve(env,np.ones(5)/5,'same')
    # vowel nuclei = top 3 local maxima separated by >=6 frames
    peaks=[i for i in range(2,len(env)-2) if env[i]==env[i-2:i+3].max() and env[i]>0.25*env.max()]
    sel=[]
    for p in sorted(peaks,key=lambda i:-env[i]):
        if all(abs(p-q)>=6 for q in sel): sel.append(p)
    sel=sorted(sel[:3])
    info=[]
    for p in sel:
        above=np.where(env>0.6*env[p])[0]
        # contiguous region around p
        l=p
        while l>0 and env[l-1]>0.6*env[p]: l-=1
        r=p
        while r<len(env)-1 and env[r+1]>0.6*env[p]: r+=1
        seg=s[p*hop:p*hop+640]
        info.append(f"{20*np.log10(env[p]+1e-9):5.1f}dB {(r-l+1)*10:3d}ms {f0(seg):4.0f}Hz")
    print(f"{w['start']:6.2f} {t:8s} | "+" | ".join(info))
