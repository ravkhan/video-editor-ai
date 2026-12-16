# Generates l1..lN.mp3 (Ibrahim, Russian) from <dir>/voice/lines.txt and trims them to t1..tN.wav.
# Usage: python3 tools/tts.py <dir> [line numbers] [--seed N]. The ElevenLabs key is injected by the network proxy.
import json, sys, os, subprocess, urllib.request
VOICE = '0gl1hEX5ilafvvSuw44p'  # Ibrahim
args = sys.argv[1:]; d = os.path.join(args.pop(0), 'voice')
seed = 11
if '--seed' in args: i = args.index('--seed'); seed = int(args[i + 1]); del args[i:i + 2]
only = set(map(int, args)) or None
lines = open(os.path.join(d, 'lines.txt'), encoding='utf-8').read().splitlines()
for i, text in enumerate(lines, 1):
    if only and i not in only: continue
    body = json.dumps({'text': text, 'previous_text': lines[i-2] if i > 1 else None, 'next_text': lines[i] if i < len(lines) else None,
                       'model_id': 'eleven_multilingual_v2', 'language_code': 'ru', 'seed': seed,
                       'voice_settings': {'stability': 0.55, 'similarity_boost': 0.85, 'style': 0.05, 'speed': 1.0}}).encode()
    req = urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{VOICE}?output_format=mp3_44100_128',
                                 data=body, headers={'Content-Type': 'application/json'})
    mp3, wav = os.path.join(d, f'l{i}.mp3'), os.path.join(d, f't{i}.wav')
    open(mp3, 'wb').write(urllib.request.urlopen(req).read())
    trim = 'silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,areverse,' \
           'silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.1,areverse'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', mp3, '-af', trim, '-ar', '44100', '-ac', '1', wav], check=True)
    print(i, 'ok', seed)
