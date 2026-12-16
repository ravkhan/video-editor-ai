# Places quiet SFX at animation events (design time) mapped to real time, writes sfx/sfx.wav; then mixes with the narration.
import json, re, subprocess, os, sys
d = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
design = json.load(open(os.path.join(d, 'design.json')))
K = json.loads(re.search(r'KNOTS = (.*?);', open(os.path.join(d, 'timing.js')).read()).group(1))
TOTAL = float(re.search(r'TOTAL = ([\d.]+)', open(os.path.join(d, 'timing.js')).read()).group(1))
D = [0]
for x in design: D.append(D[-1] + x)
def real(scene, lt):
    t = D[scene] + lt
    for (r0, d0), (r1, d1) in zip(K, K[1:]):
        if d0 <= t <= d1: return r0 + (t - d0) * (r1 - r0) / (d1 - d0)
    return K[-1][0]
EV = [  # scene, design seconds into it, sound, gain dB
 (0, 0.1, 'tick', -20), (0, 2.6, 'chime', -22), (1, 0.0, 'whoosh', -26), (1, 2.0, 'leaves', -30),
 (3, 2.45, 'stamp', -20), (5, 0.5, 'pop', -22), (6, 0.5, 'pop', -22), (6, 3.0, 'tick', -24), (7, 0.5, 'pop', -22), (7, 6.0, 'tick', -24),
 (8, 0.5, 'pop', -22), (9, 0.4, 'whoosh', -28), (11, 7.5, 'tick', -24), (12, 4.9, 'soil', -20), (12, 5.4, 'chime', -26),
 (13, 1.0, 'leaves', -28), (15, 0.0, 'whoosh', -26), (15, 3.4, 'whoosh', -26), (15, 5.8, 'pop', -20), (15, 6.6, 'tick', -24),
 (16, 0.3, 'chime', -22), (17, 5.5, 'chime', -24), (18, 0.5, 'leaves', -30),
] + [(15, 7.5 + i * 0.18, 'pop', -27) for i in range(9)]
ins, ch = [], []
for k, (sc, lt, snd, g) in enumerate(EV):
    ms = int(real(sc, lt) * 1000); ins += ['-i', os.path.join(d, 'sfx', snd + '.mp3')]
    ch.append(f'[{k}:a]aresample=48000,volume={g}dB,adelay={ms}|{ms},apad[e{k}]')
fc = ';'.join(ch) + ';' + ''.join(f'[e{k}]' for k in range(len(EV))) + f'amix=inputs={len(EV)}:normalize=0,atrim=0:{TOTAL}[o]'
out = os.path.join(d, 'sfx', 'sfx.wav')
subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', fc, '-map', '[o]', '-ac', '2', out], check=True)
nar = os.path.join(d, 'voice', 'narration.wav'); mix = os.path.join(d, 'voice', 'final.wav')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', nar, '-i', out, '-filter_complex',
  '[0:a][1:a]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=7,aresample=48000[o]', '-map', '[o]', mix], check=True)
print('ok', len(EV), 'events')
