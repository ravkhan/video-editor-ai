#!/bin/bash
# Вертикальный ролик → YouTube 16:9 (1920×1080), по бокам чёрный фон, без размытия.
# ./youtube_16x9.sh in.mp4 out.mp4
ffmpeg -v error -y -i "$1" -vf "scale=-2:1080:flags=lanczos,pad=1920:1080:(ow-iw)/2:0:black,format=yuv420p,setsar=1" \
  -c:v libx264 -preset veryfast -crf 18 -profile:v high -r 30 -color_primaries bt709 -color_trc bt709 -colorspace bt709 \
  -c:a copy -movflags +faststart "$2"
