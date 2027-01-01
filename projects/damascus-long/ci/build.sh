#!/usr/bin/env bash
# Cloud build for damascus-long: narrated 3D-timelapse (long landscape + vertical short).
set -euo pipefail
cd "$(dirname "$0")/.."
if ! command -v ffmpeg >/dev/null 2>&1; then
  echo "== installing ffmpeg"; sudo apt-get update -qq; sudo apt-get install -y -qq ffmpeg >/dev/null
fi
WORKERS="${WORKERS:-4}"; CRF="${CRF:-19}"
X264="colorprim=bt709:transfer=bt709:colormatrix=bt709:range=tv:keyint=60:min-keyint=30"
VF="scale=in_range=full:out_range=tv,format=yuv420p"
COLOR="-color_range tv -r 30 -color_primaries bt709 -color_trc bt709 -colorspace bt709"
mkdir -p out time frames/video music audio

echo "== 0. narration wav"
[ -f audio/vo.wav ] || ffmpeg -v error -y -i audio/vo.mp3 -ar 48000 -ac 2 audio/vo.wav
[ -f audio/vo_short.wav ] || ffmpeg -v error -y -i audio/vo_short.mp3 -ar 48000 -ac 2 audio/vo_short.wav
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 audio/vo.wav)
HALF=$(python3 -c "print(f'{$DUR/2:.3f}')")
SDUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 audio/vo_short.wav)
echo "long=$DUR half=$HALF short=$SDUR"

echo "== 1. mosaics"
python scripts/fetch_tiles.py damascus10 damascus12 damascus14

echo "== 2. score"
python scripts/music.py

mix() { # $1 voice wav $2 duration $3 out
  ffmpeg -v error -y -i "$1" -i music/music.wav -filter_complex \
   "[1:a]atrim=0:$2,aresample=48000[m0];[m0]loudnorm=I=-26:TP=-2:LRA=11[mus];[0:a]aresample=48000,loudnorm=I=-16:TP=-1.5:LRA=11[vo];[mus][vo]sidechaincompress=threshold=0.02:ratio=6:attack=200:release=800:level=disabled[duck];[vo][duck]amix=inputs=2:duration=first:dropout_transition=0,alimiter=limit=0.78:attack=1:release=40:level=disabled[mix]" \
   -map "[mix]" -ar 48000 "$3"
}
echo "== 3. mixes"
mix audio/vo.wav "$DUR" audio/mix_master.wav
mix audio/vo_short.wav "$SDUR" audio/mix_short.wav

encode_frames() { # $1 start_frame $2 count $3 out
  ffmpeg -v error -y -framerate 30 -start_number "$1" -i frames/video/f_%05d.jpg -frames:v "$2" \
    -vf "$VF" -c:v libx264 -preset slow -crf "$CRF" -profile:v high -level 4.1 \
    -x264-params "$X264" $COLOR -an "$3"
}
N1=$(python3 -c "print(int(round($HALF*30)))")
NTOT=$(python3 -c "print(int(round($DUR*30)))")
echo "== 4. long first half (frames 0-$N1)"
python scripts/render.py --workers "$WORKERS" --range "0:$HALF"
encode_frames 0 "$N1" out/_part1.mp4
find frames/video -maxdepth 1 -name 'f_*.jpg' -delete; df -h / || true
echo "== 5. long second half (frames $N1-$NTOT)"
python scripts/render.py --workers "$WORKERS" --range "$HALF:$DUR"
encode_frames "$N1" $((NTOT-N1)) out/_part2.mp4
rm -rf frames/video; mkdir -p frames/video
printf "file '_part1.mp4'\nfile '_part2.mp4'\n" > out/_list.txt
ffmpeg -v error -y -f concat -safe 0 -i out/_list.txt -i audio/mix_master.wav \
  -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 320k -ar 48000 -t "$DUR" \
  -movflags +faststart out/damascus-long.mp4
rm -f out/_part1.mp4 out/_part2.mp4 out/_list.txt

echo "== 6. short (condensed beats, landscape render -> blurred-pad vertical)"
NS=$(python3 -c "print(int(round($SDUR*30)))")
DAMASCUS_SHORT=1 SCRIPT_FILE=script_short.txt VO_FILE=audio/vo_short.wav \
  python scripts/render.py --workers "$WORKERS"
encode_frames 0 "$NS" out/_short_land.mp4
rm -rf frames/video
ffmpeg -v error -y -i out/_short_land.mp4 -i audio/mix_short.wav -filter_complex \
 "[0:v]split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=20:5,eq=brightness=-0.28[bg];[b]scale=1080:-2[fg];[bg][fg]overlay=0:656,setsar=1[v]" \
 -map "[v]" -map 1:a -c:v libx264 -preset slow -crf "$CRF" -profile:v high -level 4.1 \
 -x264-params "$X264" $COLOR -c:a aac -b:a 256k -ar 48000 -movflags +faststart out/damascus-short.mp4
rm -f out/_short_land.mp4

echo "== 7. deliverables + QA sheet"
python scripts/render.py --stills --sheet
python scripts/make_deliverables.py
cp out/captions.srt out/captions-long.srt 2>/dev/null || true
ls -lh out/ || true; df -h / || true
