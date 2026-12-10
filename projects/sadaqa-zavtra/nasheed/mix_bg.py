# Mixes the vocal-only background (nasheed/hum1.mp3) under a narration track, ducking it while the voice speaks.
# Usage: python3 nasheed/mix_bg.py <narration.wav> <video.mp4> <out.mp4>
import subprocess, sys, os
here = os.path.dirname(os.path.abspath(__file__))
voice, video, out = sys.argv[1:4]
dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', video]))
fc = (f'[1:a]aloop=loop=-1:size=2e9,atrim=0:{dur},volume=0.32,afade=t=in:d=1.5,afade=t=out:st={dur-2.5}:d=2.5[bg];'
      f'[0:a]asplit=2[v][sc];'
      f'[bg][sc]sidechaincompress=threshold=0.02:ratio=5:attack=30:release=500:makeup=1[duck];'
      f'[v][duck]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000[a]')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', voice, '-i', os.path.join(here, 'hum1.mp3'), '-i', video,
                '-filter_complex', fc, '-map', '2:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
                '-movflags', '+faststart', out], check=True)
print('ok', out)
