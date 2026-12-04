#!/usr/bin/env bash
# Buat potongan orang-tanpa-latar untuk efek teks di belakang kepala.
# Pakai (di folder proyek): bash ../.claude/skills/gaya-ustad-taysir/scripts/cutouts.sh a:7.7:2.2 b:22.4:2.2 c:33.6:2.8
# Tiap argumen = huruf:mulai:durasi -> assets/cut-<huruf>.webm. Mulai ~0.2 s sebelum efek, selesai ~0.1 s sesudahnya.
# Lambat (~2 fps di CPU): jalankan di background. Jangan lewati dip/transisi bawaan video.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../../../.." && pwd)"
export NODE_USE_ENV_PROXY=1 NODE_EXTRA_CA_CERTS=/root/.ccr/ca-bundle.crt NODE_NO_WARNINGS=1 ONNXRUNTIME_NODE_INSTALL_CUDA=skip
for spec in "$@"; do
  IFS=: read -r k s d <<<"$spec"
  ffmpeg -v error -y -ss "$s" -t "$d" -i assets/source.mp4 -an -c:v libx264 -crf 14 -g 30 -pix_fmt yuv420p "assets/seg-$k.mp4"
  node "$ROOT/.claude/skills/hyperframes/scripts/plugin-cli.mjs" remove-background "assets/seg-$k.mp4" -o "assets/cut-$k.webm" --quality best 2>&1 | grep -v -i -E 'telemetry|frame [0-9]' | tail -2
  echo "cut-$k.webm  (mulai $s, durasi $d)"
done
