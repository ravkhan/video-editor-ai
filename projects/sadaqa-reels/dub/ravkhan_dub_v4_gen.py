import json, subprocess, sys, base64
model, stab, style, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
A="́"
S = [
 f"Ваша са{A}дака{A} на святых землях, в Меди{A}не и Мекке.",
 f"Мы закупаем воду и привозим её к мечети Пророка саллаллаху алейхи вассалям.",
 f"Весь день у ворот мечети паломники берут эту воду. И каждый глоток иншаАллах станет наградой для вас.",
 f"Мы угощаем гостей Аллаха лучшими финиками Меди{A}ны.",
 f"Ваша са{A}дака{A} доходит до людей — из рук в руки.",
 f"А Коран для мечети Пророка — это са{A}дака{A} джа{A}рия. Награда, которая не прерывается.",
 f"Передайте са{A}даку{A} через нас.",
 f"Каждому мы отправляем видеоотчёт.",
 f"Пишите в Директ... «Ваша са{A}дака{A}».",
 f"Пусть Аллах примет вашу са{A}даку{A}.",
]
text = " ".join(S)
body = {"text": text, "model_id": model,
        "voice_settings": {"stability": stab, "similarity_boost": 1.0, "style": style, "use_speaker_boost": True, "speed": float(sys.argv[5]) if len(sys.argv)>5 else 1.0}}
r = subprocess.run(["curl","-s","-X","POST",
  "https://api.elevenlabs.io/v1/text-to-speech/sgwHGyYGkhvF8IVzPnUA/with-timestamps?output_format=mp3_44100_128",
  "-H","xi-api-key: x","-H","Content-Type: application/json","--data",json.dumps(body)],capture_output=True,text=True)
d = json.loads(r.stdout)
if "audio_base64" not in d: print(r.stdout[:500]); sys.exit(1)
open(out+".mp3","wb").write(base64.b64decode(d["audio_base64"]))
al = d["alignment"]
chars, st, en = al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]
# sentence boundaries: find end time of each sentence by walking chars
assert "".join(chars)==text, ("mismatch", len(chars), len(text))
bounds=[]; pos=0
for s in S:
    bounds.append(pos); pos += len(s)+1
res=[]
for k,i in enumerate(bounds):
    j = (bounds[k+1]-1) if k+1<len(bounds) else len(chars)-1
    while chars[j]==" ": j-=1
    res.append((st[i], en[j]))
json.dump({"sentences":S,"times":res,"chars":chars,"st":st,"en":en}, open(out+".json","w"), ensure_ascii=False)
for s,(a,b) in zip(S,res): print(f"{a:6.2f}-{b:6.2f} ({b-a:4.2f}) {s}")
