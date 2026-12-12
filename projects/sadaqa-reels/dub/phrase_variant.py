import json,subprocess,sys
name,s1,s2,speed=sys.argv[1],sys.argv[2],sys.argv[3],float(sys.argv[4])
d=json.load(open("v4.json")); S=d["sentences"]
body={"text":s1+" "+s2,"model_id":"eleven_multilingual_v2","previous_text":S[0],"next_text":S[3],
 "voice_settings":{"stability":0.5,"similarity_boost":1.0,"style":0,"use_speaker_boost":True,"speed":speed}}
subprocess.run(["curl","-s","-X","POST","https://api.elevenlabs.io/v1/text-to-speech/sgwHGyYGkhvF8IVzPnUA?output_format=mp3_44100_128","-H","xi-api-key: x","-H","Content-Type: application/json","--data",json.dumps(body),"-o",f"{name}.mp3"])
plain=(s1+" "+s2).replace("́","")
subprocess.run(["curl","-s","-X","POST","https://api.elevenlabs.io/v1/forced-alignment","-H","xi-api-key: x","-F",f"file=@{name}.mp3","--form-string","text="+plain,"-o",f"{name}.fa.json"])
