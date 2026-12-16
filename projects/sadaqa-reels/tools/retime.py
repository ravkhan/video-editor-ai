# Fits each scene to its narration line and writes <dir>/timing.js and <dir>/voice/timing.json.
# Line i plays in scene i; the last line plays on the end card. Needs <dir>/design.json (node tools/render.js <dir> --design).
import json, subprocess, os, sys
d = sys.argv[1]
design = json.load(open(os.path.join(d, 'design.json')))     # scene lengths + outro length (design seconds)
n = len(design)
import glob
nl = len(glob.glob(os.path.join(d, 'voice', 't*.wav')))  # n lines (last on end card) or n-1 (end card silent)
dur = [float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0',
       os.path.join(d, 'voice', f't{i}.wav')])) for i in range(1, nl + 1)]
if nl == n - 1: dur.append(-9)  # silent end card keeps its design length
LEAD, TAIL = float(os.environ.get('LEAD', 0.45)), float(os.environ.get('TAIL', 0.85))
lead = [0.6] + [LEAD] * (n - 2) + [1.3]
newdur = [round(max(4.0, lead[i] + dur[i] + TAIL), 2) for i in range(n - 1)] + [round(max(design[-1], lead[-1] + dur[-1] + 2.4), 2)]
R, Dd = [0.0], [0.0]
for i in range(n): R.append(round(R[-1] + newdur[i], 2)); Dd.append(Dd[-1] + design[i])
knots = [[R[i], Dd[i]] for i in range(n)] + [[R[n], Dd[n - 1] + newdur[-1]]]  # end card runs in real time
cues = [[round(R[i] + lead[i] - 0.1, 2), round(R[i + 1] - 0.25, 2)] for i in range(n - 1)]
open(os.path.join(d, 'timing.js'), 'w').write('// Scene timing fitted to the narration. Real time -> design time.\n'
    f'window.KNOTS = {json.dumps(knots)};\nwindow.CUE_REAL = {json.dumps(cues)};\nwindow.TOTAL = {R[-1]};\n'
    f'window.LINE_STARTS = {json.dumps([round(R[i] + lead[i], 2) for i in range(nl)])};\n')
json.dump({'line_starts': [round(R[i] + lead[i], 2) for i in range(nl)], 'total': R[-1]}, open(os.path.join(d, 'voice', 'timing.json'), 'w'))
print(d, 'scenes', newdur, 'total', R[-1])
