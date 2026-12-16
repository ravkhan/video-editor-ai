# Word timings for kinetic subtitles: forced-aligns each t<i>.wav with its line, writes <dir>/voice/words.json
import json, os, sys, requests
d = os.path.join(sys.argv[1], 'voice')
lines = [l for l in open(os.path.join(d, 'lines.txt'), encoding='utf-8').read().splitlines() if l.strip()]
out = []
for i, line in enumerate(lines, 1):
    plain = line.replace('́', '')
    r = requests.post('https://api.elevenlabs.io/v1/forced-alignment', headers={'xi-api-key': 'x'},
                      files={'file': open(os.path.join(d, f't{i}.wav'), 'rb')}, data={'text': plain}, timeout=300)
    r.raise_for_status()
    words = [[w['text'], round(w['start'], 3), round(w['end'], 3)] for w in r.json()['words'] if w['text'].strip()]
    out.append(words); print(i, len(words), words[:3])
json.dump(out, open(os.path.join(d, 'words.json'), 'w'), ensure_ascii=False)
