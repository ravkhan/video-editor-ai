# Generates vocal-only background variants with ElevenLabs Music. Usage: python3 gen_bg.py name ...
import json, sys, urllib.request
NO = ("Vocals only, a cappella. Absolutely no musical instruments of any kind: no percussion, no drums, no daf, "
      "no claps, no beats, no synths, no pads, no strings, no piano, no guitar, no oud, no bass. No words, no lyrics. ")
P = {
 'hum2': "A single warm male voice softly singing a slow, wordless melody on 'ooh' and 'aah' in the Arabic maqam Hijaz, "
         "intimate and heartfelt like a solo nasheed, gentle vibrato, close and calm, quiet enough to sit under spoken narration. ",
 'hum3': "A deep, low male choir holding long sustained 'aah' chords in maqam Bayati, very slow and dark, solemn and reflective, "
         "like a night of remembrance, a soft cushion of voices that rises gently towards the end. ",
 'hum4': "A small group of soft male voices singing a gentle, hopeful wordless nasheed melody on 'ooh', warm and bright, "
         "flowing and peaceful, moderate slow tempo, with a lead voice and soft harmonies, uplifting towards a calm ending. ",
}
for name in sys.argv[1:]:
    body = json.dumps({'prompt': P[name] + NO, 'music_length_ms': 60000, 'model_id': 'music_v1'}).encode()
    req = urllib.request.Request('https://api.elevenlabs.io/v1/music?output_format=mp3_44100_128', data=body, headers={'Content-Type': 'application/json'})
    try:
        open(f'{name}.mp3', 'wb').write(urllib.request.urlopen(req, timeout=300).read()); print(name, 'ok')
    except urllib.error.HTTPError as e:
        print(name, 'ERR', e.code, e.read()[:300])
