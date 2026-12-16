#!/bin/bash
# Palm promo reel, variant A: corrected hadith source caption + voiceover.
# usage: SRC=<original Posadka_palm_reel.mp4> bash src/build.sh   (run from projects/palm-promo, after python3 src/tts.py)
# assets/patch.png  — clean background patch (feathered) over the old caption «аль-Бухари, Муслим»
# assets/newtext.png — «аль-Бухари 2320, Муслим 1553», Montserrat 700, 35px, letter-spacing 2.5, #b59c51
set -e
mkdir -p build out
ffmpeg -v error -y -i "$SRC" -loop 1 -i assets/patch.png -loop 1 -i assets/newtext.png -filter_complex "
[1]format=rgba,trim=0:27,setpts=PTS-STARTPTS[p];[2]format=rgba,trim=0:27,setpts=PTS-STARTPTS,fade=in:st=7.03:d=0.37:alpha=1,fade=out:st=9.75:d=0.45:alpha=1[t];
[0:v][p]overlay=130:1325:enable='between(t,6.95,10.25)'[a];[a][t]overlay=0:0,format=yuv420p" -c:v libx264 -crf 12 -preset slow -r 30 build/src_fixed.mp4
# hold the full hadith frame (9.7 s, before its dissolve) 1.7 s longer so the hadith line fits
ffmpeg -v error -y -i build/src_fixed.mp4 -i build/tts/line_0.wav -i build/tts/line_1.wav -i build/tts/line_2.wav -i build/tts/line_3.wav -i build/tts/line_4.wav -filter_complex "
[0:v]trim=0:9.7,setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration=1.7[a];[0:v]trim=9.7,setpts=PTS-STARTPTS[b];[a][b]concat=n=2:v=1:a=0,format=yuv420p[v];
[1]adelay=250:all=1[x0];[2]adelay=4600:all=1[x1];[3]adelay=12000:all=1[x2];[4]adelay=17300:all=1[x3];[5]adelay=23400:all=1[x4];
[x0][x1][x2][x3][x4]amix=inputs=5:normalize=0,apad,atrim=0:28.7,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[au]" -map "[v]" -map "[au]" -c:v libx264 -crf 17 -preset slow -r 30 -c:a aac -b:a 192k -movflags +faststart out/palm_A.mp4
