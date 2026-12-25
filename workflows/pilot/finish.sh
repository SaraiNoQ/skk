#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p "${1:-exports}"
film="${1:-exports}/与谁共天下 - 天子拔剑 - 两分钟样片"
for k in $(seq -w 0 23); do test -f "parts/chunk$k.ts.ok" && echo "file 'parts/chunk$k.ts'"; done > reels.txt
test "$(wc -l <reels.txt)" = 24
ffmpeg -y -v error -f concat -safe 0 -i reels.txt -i mix.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 256k -ar 48000 -metadata title="与谁共天下　第一集 天子拔剑" -movflags +faststart "$film.mp4"
cp channel/episodes/pilot/build/subtitles.srt "$film.srt"
ffprobe -loglevel error -show_entries stream=codec_name,duration,width,height,avg_frame_rate,nb_frames,channels,start_time -of compact "$film.mp4"
