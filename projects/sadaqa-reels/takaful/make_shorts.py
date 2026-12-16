# Cuts short reels from the finished film: chosen scenes (by real time from timing.js) + the logo end card, 0.3 s crossfades.
import json, re, subprocess, os, sys
d = os.path.dirname(os.path.abspath(__file__)); film = sys.argv[1]
tj = open(os.path.join(d, 'timing.js')).read()
K = [k[0] for k in json.loads(re.search(r'KNOTS = (.*?);', tj).group(1))]; TOTAL = K[-1]
SHORTS = {'short1-kto-takie-takaful': [1, 2, 3, 4], 'short2-vakf-palmy-sirot': [10, 11, 12, 13],
          'short3-160000-palm': [0, 14, 15, 16], 'short4-hadis-o-sirote': [2, 17, 18]}
X = 0.3
for name, sc in SHORTS.items():
    segs = []  # merge consecutive scenes into one segment
    for s in sc:
        if segs and segs[-1][1] == K[s]: segs[-1][1] = K[s + 1]
        else: segs.append([K[s], K[s + 1]])
    segs.append([K[-2], TOTAL])  # end card
    ins, fv, fa = [], [], []
    for i, (a, b) in enumerate(segs):
        ins += ['-ss', f'{a:.3f}', '-t', f'{b - a:.3f}', '-i', film]
    lv, la, off = '[0:v]', '[0:a]', segs[0][1] - segs[0][0]
    for i in range(1, len(segs)):
        off -= X
        fv.append(f'{lv}[{i}:v]xfade=transition=fade:duration={X}:offset={off:.3f}[v{i}]'); lv = f'[v{i}]'
        fa.append(f'{la}[{i}:a]acrossfade=d={X}[a{i}]'); la = f'[a{i}]'
        off += segs[i][1] - segs[i][0]
    out = os.path.join(d, 'out', name + '.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fv + fa) + f';{la}loudnorm=I=-14:TP=-1.5:LRA=7,aresample=48000[ao]',
                    '-map', lv, '-map', '[ao]', '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-pix_fmt', 'yuv420p',
                    '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out], check=True)
    print(name, round(off, 1), 's')
