# -*- coding: utf-8 -*-
"""Prepend the RAVKHAN logo intro to the finished vertical reel. Nothing of the reel is cut.

usage: python3 intro.py   (after build.py)  -> ../out/camel_farm_intro.mp4
Intro: logo (unchanged file) on its own white background, fade-in, then a dissolve into the video.
During the dissolve the video's first frame is held, so every original frame is still shown.
"""
import os, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
LOGO = f"{PROJ}/assets/logo_ravkhan.png"
IN = f"{PROJ}/out/camel_farm.mp4"
OUT = f"{PROJ}/out/camel_farm_intro.mp4"
INTRO = 2.6      # seconds before the video's own first frame
XF = 0.5         # dissolve
FADE_IN = 0.7
BG = "0xfefefe"  # the logo's own background
SIZE = 820       # logo width on the 1080 frame


def main():
    off = INTRO - XF
    fc = ";".join([
        f"color=c={BG}:s=1080x1920:r=30:d={INTRO}[bg]",
        f"[0:v]scale={SIZE}:{SIZE}:flags=lanczos,format=rgb24[lg]",
        f"[bg][lg]overlay=(W-w)/2:(H-h)/2-40,format=yuv420p,fade=t=in:st=0:d={FADE_IN}:color=white[intro]",
        f"[1:v]tpad=start_duration={XF}:start_mode=clone,setpts=PTS-STARTPTS[main]",
        f"[intro][main]xfade=transition=fade:duration={XF}:offset={off:.3f},format=yuv420p[vout]",
        f"[1:a]adelay={int(INTRO * 1000)}:all=1[aout]",
    ])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", "30", "-t", str(INTRO), "-i", LOGO,
                    "-i", IN, "-filter_complex", fc, "-map", "[vout]", "-map", "[aout]",
                    "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-profile:v", "high", "-pix_fmt", "yuv420p",
                    "-r", "30", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                    "-color_range", "tv", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", OUT], check=True)
    print("->", OUT)


if __name__ == "__main__":
    main()
