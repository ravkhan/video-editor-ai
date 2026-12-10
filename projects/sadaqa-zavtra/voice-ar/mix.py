# Builds narration.wav: places each trimmed line t1..t9.wav at its start time,
# then adds light EQ, compression, a soft room echo and loudness normalisation (-14 LUFS).
import json, subprocess, os
here = os.path.dirname(os.path.abspath(__file__))
tm = json.load(open(os.path.join(here, 'timing.json')))
inputs, chains = [], []
for i, st in enumerate(tm['line_starts'], 1):
    inputs += ['-i', os.path.join(here, f't{i}.wav')]
    ms = int(st * 1000)
    chains.append(f'[{i-1}:a]adelay={ms}|{ms},apad[a{i}]')
mix = ''.join(f'[a{i}]' for i in range(1, 10))
fc = ';'.join(chains) + f';{mix}amix=inputs=9:normalize=0:duration=longest,atrim=0:{tm["total"]},' \
     'highpass=f=70,equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3500:t=q:w=1.2:g=2,' \
     'acompressor=threshold=-20dB:ratio=3:attack=10:release=200,' \
     'aecho=0.85:0.6:45|90:0.18|0.10,loudnorm=I=-14:TP=-1.5:LRA=7,aresample=48000[out]'
subprocess.run(['ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex', fc, '-map', '[out]', '-ac', '2',
                os.path.join(here, 'narration.wav')], check=True)
print('ok')
