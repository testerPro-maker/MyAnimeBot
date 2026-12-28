#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"
for tool in blender espeak-ng ffmpeg; do
    command -v "$tool" >/dev/null 2>&1 || {
        printf 'Required tool not found: %s\n' "$tool" >&2
        exit 1
    }
done

mkdir -p output
blender -b -t "${BLENDER_THREADS:-4}" --python make_roblox_video.py

espeak-ng -v uz -s 145 -w output/system.wav "Har biringizga kasb va kuch berildi!"
espeak-ng -v uz -s 145 -w output/crowd.wav "Kitobxon?! Iblisni kitob bilan urasanmi?"
espeak-ng -v uz -s 145 -w output/girl.wav "Sen omadsizsan. Oramizda hammasi tugadi."
espeak-ng -v uz -s 145 -w output/love.wav "Men sizni sevaman!"
espeak-ng -v uz -s 145 -w output/guard.wav "Iblislar bilan jangda zaiflardan foyda yo'q. Ket!"

ffmpeg -y \
    -i output/blender_part.mp4 \
    -i output/system.wav \
    -i output/crowd.wav \
    -i output/girl.wav \
    -i output/love.wav \
    -i output/guard.wav \
    -filter_complex \
    "[1:a]adelay=7000[a1];[2:a]adelay=18000[a2];[3:a]adelay=28000[a3];[4:a]adelay=34000[a4];[5:a]adelay=38000[a5];[a1][a2][a3][a4][a5]amix=inputs=5:duration=longest:normalize=0,apad,atrim=duration=60[a]" \
    -map 0:v:0 -map "[a]" \
    -vf "scale=720:1280:flags=lanczos,fps=24" \
    -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p \
    -c:a aac -b:a 128k -t 60 -movflags +faststart \
    output/boshqa_dunyo_1.mp4
