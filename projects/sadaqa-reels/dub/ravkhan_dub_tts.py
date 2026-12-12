import json, subprocess, sys, os
out = sys.argv[1]
lines = [
 (0.22, "Ваша садака́ на святых землях — в Медине и Мекке."),
 (3.58, "Мы закупаем воду и привозим её к мечети Пророка, саллялла́ху але́йхи ва салла́м."),
 (8.82, "Весь день у ворот мечети паломники берут эту воду. И каждый глоток, ин ша Алла́х, станет наградой для вас."),
 (20.86, "Мы угощаем гостей Аллаха лучшими финиками Медины."),
 (24.42, "Ваша садака́ доходит до людей — из рук в руки."),
 (27.72, "А Коран для мечети Пророка — это садака́ джа́рия: награда, которая не прерывается."),
 (33.48, "Передайте садаку́ через нас."),
 (35.70, "Каждому мы отправляем видеоотчёт."),
 (38.10, "Пишите в Директ... «Ваша садака́»."),
 (40.72, "Пусть Аллах примет вашу садаку́."),
]
json.dump(lines, open(os.path.join(out, "lines.json"), "w"), ensure_ascii=False)
for i, (t, txt) in enumerate(lines):
    body = json.dumps({"text": txt, "model_id": "eleven_multilingual_v2",
        "voice_settings": {"stability": 0.55, "similarity_boost": 0.85, "speed": 1.0}})
    f = os.path.join(out, f"l{i:02d}.mp3")
    r = subprocess.run(["curl", "-s", "-X", "POST",
        "https://api.elevenlabs.io/v1/text-to-speech/sgwHGyYGkhvF8IVzPnUA?output_format=mp3_44100_128",
        "-H", "xi-api-key: x", "-H", "Content-Type: application/json", "--data", body,
        "-o", f, "-w", "%{http_code}"], capture_output=True, text=True)
    # trim silence edges and measure
    subprocess.run(["ffmpeg","-v","error","-y","-i",f,"-af",
        "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse",
        "-ar","44100","-ac","1",f[:-4]+".wav"])
    d = float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f[:-4]+".wav"],capture_output=True,text=True).stdout)
    print(i, r.stdout, f"{d:.2f}s", txt)
