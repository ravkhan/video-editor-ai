import json,sys,re,subprocess,numpy as np
audio, fa = sys.argv[1], sys.argv[2]
d=json.load(open(fa)); C=d["characters"]
t="".join(c["text"] for c in C)
subprocess.run(["ffmpeg","-v","error","-y","-i",audio,"-ac","1","-ar","16000","-f","s16le","_a.raw"])
x=np.fromfile("_a.raw",dtype=np.int16).astype(float)/32768; sr=16000
def pitch(seg):
    seg=seg-seg.mean()
    if len(seg)<480: return 0
    ac=np.correlate(seg,seg,'full')[len(seg)-1:]; lo,hi=sr//300,sr//70
    k=np.argmax(ac[lo:hi])+lo
    return sr/k if ac[k]>0.3*ac[0] else 0
for m in re.finditer(r"(?i)садак\w|медин\w", t):
    out=[]
    for i in range(m.start(),m.end()):
        ch=C[i]
        if ch["text"].lower() in "аеиоуыэюя":
            a,b=int(ch["start"]*sr),int(ch["end"]*sr); s=x[a:b]
            out.append(f"{ch['text']}:{(ch['end']-ch['start'])*1000:3.0f}ms {20*np.log10(np.sqrt(np.mean(s**2))+1e-9):5.1f}dB {pitch(s):3.0f}Hz")
    print(f"{C[m.start()]['start']:6.2f} {m.group():7s} | "+" | ".join(out))
