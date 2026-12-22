# -*- coding: utf-8 -*-
"""Final milk reel: milk_reel.mp4 + 2.5 s held last frame with the approved subscribe sign.

usage: python3 milk_final.py (after clip_milk.py and milk_end.py) -> ../out/milk_reel_final.mp4
The yellow mark is already in the frame (bottom right), so it stays on the held frame too.
"""
import os, subprocess

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOLD = 2.5
src = f"{PROJ}/out/milk_reel.mp4"
dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                     "stream=duration", "-of", "csv=p=0", src]).decode())
fc = (f"[0:v]tpad=stop_mode=clone:stop_duration={HOLD}[v];"
      f"[1:v]format=rgba,fade=t=in:st=0:d=0.3:alpha=1,setpts=PTS-STARTPTS+{dur:.3f}/TB[s];"
      f"[v][s]overlay=0:420:eof_action=pass:format=auto,format=yuv420p[vout];"
      f"[0:a]apad,atrim=duration={dur + HOLD:.3f}[aout]")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src,
                "-loop", "1", "-framerate", "30", "-t", str(HOLD), "-i", f"{PROJ}/build/milk_end.png",
                "-filter_complex", fc, "-map", "[vout]", "-map", "[aout]", "-t", f"{dur + HOLD:.3f}",
                "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-profile:v", "high", "-pix_fmt", "yuv420p",
                "-r", "30", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart",
                f"{PROJ}/out/milk_reel_final.mp4"], check=True)
