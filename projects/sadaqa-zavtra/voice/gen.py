# Generates narration lines l1..l9.mp3 from lines.txt with ElevenLabs (key injected by the network proxy).
import json, sys, urllib.request
VOICE = '0gl1hEX5ilafvvSuw44p'  # Ibrahim
only = set(map(int, sys.argv[1:])) or None
lines = open('lines.txt', encoding='utf-8').read().splitlines()
for i, text in enumerate(lines, 1):
    if only and i not in only: continue
    body = json.dumps({'text': text, 'previous_text': lines[i-2] if i > 1 else None, 'next_text': lines[i] if i < len(lines) else None, 'model_id': 'eleven_multilingual_v2', 'language_code': 'ru', 'seed': 11,
                       'voice_settings': {'stability': 0.55, 'similarity_boost': 0.85, 'style': 0.05, 'speed': 1.0}}).encode()
    req = urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{VOICE}?output_format=mp3_44100_128',
                                 data=body, headers={'Content-Type': 'application/json'})
    open(f'l{i}.mp3', 'wb').write(urllib.request.urlopen(req).read())
    print(i, 'ok')
