# Builds <dir>/voice/narration.wav from t1..tN.wav at their start times (light EQ, compression, room echo, -14 LUFS)
# and, given a video, muxes it: python3 tools/mix.py <dir> [video.mp4 out.mp4]
import json, subprocess, os, sys
d = sys.argv[1]; v = os.path.join(d, 'voice')
tm = json.load(open(os.path.join(v, 'timing.json')))
inputs, chains = [], []
for i, st in enumerate(tm['line_starts'], 1):
    inputs += ['-i', os.path.join(v, f't{i}.wav')]; ms = int(st * 1000)
    chains.append(f'[{i-1}:a]adelay={ms}|{ms},apad[a{i}]')
n = len(tm['line_starts'])
fc = ';'.join(chains) + ';' + ''.join(f'[a{i}]' for i in range(1, n + 1)) + f'amix=inputs={n}:normalize=0:duration=longest,atrim=0:{tm["total"]},' \
     'highpass=f=70,equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3500:t=q:w=1.2:g=2,acompressor=threshold=-20dB:ratio=3:attack=10:release=200,' \
     'aecho=0.85:0.6:45|90:0.18|0.10,loudnorm=I=-14:TP=-1.5:LRA=7,aresample=48000[out]'
wav = os.path.join(v, 'narration.wav')
subprocess.run(['ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex', fc, '-map', '[out]', '-ac', '2', wav], check=True)
if len(sys.argv) > 3:
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', sys.argv[2], '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                    '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', sys.argv[3]], check=True)
print('ok')
