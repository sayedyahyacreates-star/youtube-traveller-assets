#!/usr/bin/env bash
# Cloud build for bangladesh-long on a GitHub-hosted runner.
# The film is 596.5 s (17,895 frames at 30 fps), rendered in two halves.
set -euo pipefail
cd "$(dirname "$0")/.."

# Install ffmpeg if missing (GitHub runners don't include it)
if ! command -v ffmpeg >/dev/null 2>&1; then
  echo "== installing ffmpeg"
  sudo apt-get update -qq
  sudo apt-get install -y -qq ffmpeg >/dev/null
fi
ffmpeg -version | head -1

WORKERS="${WORKERS:-4}"
CRF="${CRF:-19}"
X264="colorprim=bt709:transfer=bt709:colormatrix=bt709:range=tv:keyint=90:min-keyint=30"
VF="scale=in_range=full:out_range=tv,format=yuv420p"
COLOR="-color_range tv -r 30 -color_primaries bt709 -color_trc bt709 -colorspace bt709"

mkdir -p out time frames/video

# Build the full WAV from parts if needed
if [ ! -f audio/vo_raw.wav ] && ls audio/vo_parts/vo_raw.wav.part-* >/dev/null 2>&1; then
  cat audio/vo_parts/vo_raw.wav.part-* > audio/vo_raw.wav
fi

echo "== 1. Fetch Bangladesh mosaics from library (already synced)"
# Mosaics are already synced from the shared library; fetch_tiles uses library paths
python scripts/fetch_tiles.py bgd7 bgd8 bgd9 cht10 ctg11 delta10 dhaka11 dhaka12 sundarbans10 sylhet10 stmartin10 stmartin12

echo "== 2. score, cue sheet, audio mix"
python scripts/music.py
python scripts/make_cues.py
python scripts/audio_mix.py

echo "== 3. first half 0.00-298.25 s (frames 0-8975)"
python scripts/render.py --workers "$WORKERS" --range 0:298.25
ffmpeg -v error -y -framerate 30 -start_number 0 -i frames/video/f_%05d.jpg -frames:v 8976 \
  -vf "$VF" -c:v libx264 -preset slow -crf "$CRF" -profile:v high -level 4.1 \
  -x264-params "$X264" $COLOR -an out/_part1.mp4
find frames/video -maxdepth 1 -name 'f_*.jpg' -delete
df -h / || true

echo "== 4. second half 298.25-596.50 s (frames 8976-17895)"
python scripts/render.py --workers "$WORKERS" --range 298.25:596.5
ffmpeg -v error -y -framerate 30 -start_number 8976 -i frames/video/f_%05d.jpg -frames:v 8920 \
  -vf "$VF" -c:v libx264 -preset slow -crf "$CRF" -profile:v high -level 4.1 \
  -x264-params "$X264" $COLOR -an out/_part2.mp4
rm -rf frames/video

echo "== 5. stitch + mux final mix"
printf "file '_part1.mp4'\nfile '_part2.mp4'\n" > out/_list.txt
# alimiter (peak ceiling −2.2 dBFS, no auto-level) keeps the AAC-decoded true peak below −1.2 dBFS
ffmpeg -v error -y -f concat -safe 0 -i out/_list.txt -i audio/mix_master.wav \
  -map 0:v:0 -map 1:a:0 -c:v copy \
  -af "alimiter=limit=0.78:attack=1:release=40:level=disabled" \
  -c:a aac -b:a 320k -ar 48000 -t 596.5 -movflags +faststart out/bangladesh-long.mp4
rm -f out/_part1.mp4 out/_part2.mp4 out/_list.txt

echo "== 6. deliverables"
python scripts/make_deliverables.py
ls -la out/ || true
df -h / || true
