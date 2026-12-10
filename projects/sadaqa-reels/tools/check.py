# Transcribes t*.wav of each dir with faster-whisper and prints durations + text.
import sys, glob, os, subprocess, numpy as np
from faster_whisper import WhisperModel
m = WhisperModel('medium', device='cpu', compute_type='int8')
for d in sys.argv[1:]:
    for f in sorted(glob.glob(f'{d}/voice/t*.wav'), key=lambda x: int(x.split('/t')[-1][:-4])):
        raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', f, '-f', 's16le', '-ac', '1', '-ar', '16000', '-'])
        a = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
        segs, _ = m.transcribe(a, language='ru', beam_size=5)
        print(f, f'{len(a)/16000:.2f}s', ' '.join(s.text.strip() for s in segs), flush=True)
