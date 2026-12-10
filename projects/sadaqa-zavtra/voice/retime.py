# Fits scene lengths to the narration lines t1..t9.wav and writes ../timing.js and timing.json.
import json, subprocess, os
here = os.path.dirname(os.path.abspath(__file__))
dur = [float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0',
       os.path.join(here, f't{i}.wav')])) for i in range(1, 10)]
D = [0, 6, 12, 17, 24, 30, 36, 44, 49, 54]          # design-time scene boundaries in scene.html
lead = [0.5, 0.5, 0.4, 0.5, 0.5, 0.5, 0.5, 0.5, 1.2]  # pause before each line
MIN = 4.5                                            # shortest a scene may get
newdur = [round(max(MIN, lead[i] + dur[i] + 0.8), 2) for i in range(9)]
R = [0.0]
for d in newdur: R.append(round(R[-1] + d, 2))
cue_scenes = [0, 1, 3, 4, 5, 6, 7]
open(os.path.join(here, '..', 'timing.js'), 'w').write(
    '// Scene timing fitted to the narration (voice/). Real time -> design time.\n'
    f'window.KNOTS = {json.dumps([[R[i], D[i]] for i in range(10)])};\n'
    f'window.CUE_REAL = {json.dumps([[round(R[s] + 0.35, 2), round(R[s + 1] - 0.3, 2)] for s in cue_scenes])};\n'
    f'window.TOTAL = {R[-1]};\n')
json.dump({'line_starts': [round(R[i] + lead[i], 2) for i in range(9)], 'total': R[-1]}, open(os.path.join(here, 'timing.json'), 'w'))
print('scenes', newdur, 'total', R[-1])
