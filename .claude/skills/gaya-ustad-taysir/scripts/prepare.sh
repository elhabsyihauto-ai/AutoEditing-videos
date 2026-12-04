#!/usr/bin/env bash
# Siapkan proyek gaya-ustad-taysir baru dari satu video.
# Pakai: bash .claude/skills/gaya-ustad-taysir/scripts/prepare.sh <video.mp4> <nama-folder-proyek>
# Hasil: <proyek>/assets/source.mp4 (keyframe rapat), transkrip, scaffold, lalu cetak
#        kata+waktu, waktu dip/transisi, posisi peci per 0.5 s, dan lembar frame per detik.
set -euo pipefail
VIDEO="$(realpath "$1")"; PROJ="$2"
ROOT="$(cd "$(dirname "$0")/../../../.." && pwd)"
SK="$ROOT/.claude/skills/gaya-ustad-taysir"
OUT="${SCRATCH:-/tmp}"
export NODE_USE_ENV_PROXY=1 NODE_EXTRA_CA_CERTS=/root/.ccr/ca-bundle.crt NODE_NO_WARNINGS=1
mkdir -p "$ROOT/$PROJ/assets" "$ROOT/$PROJ/compositions"
cd "$ROOT/$PROJ"
for f in package.json hyperframes.json AGENTS.md CLAUDE.md .gitignore; do [ -e "$f" ] || cp "$SK/template/$f" . ; done
[ -f generate.py ] || cp "$SK/template/generate.py" .
sed -i "s/\"name\": \"[^\"]*\"/\"name\": \"$PROJ\"/" package.json
[ -f meta.json ] || printf '{\n  "id": "%s",\n  "name": "%s",\n  "createdAt": "%s"\n}\n' "$PROJ" "$PROJ" "$(date -u +%FT%TZ)" > meta.json

ffprobe -v error -show_entries format=duration:stream=codec_type,width,height,r_frame_rate -of compact "$VIDEO"
ffmpeg -v error -y -i "$VIDEO" -r 30 -c:v libx264 -crf 16 -preset medium -g 24 -pix_fmt yuv420p -c:a aac -b:a 192k -ar 48000 assets/source.mp4
node "$ROOT/.claude/skills/hyperframes/scripts/plugin-cli.mjs" transcribe assets/source.mp4 --model small --language id 2>&1 | grep -i transcrib || true

echo "== KATA [mulai-selesai]"
python3 - <<'EOF'
import json
d=json.load(open('assets/transcript.json')); w=d if isinstance(d,list) else d.get('words',d)
print(' '.join(f"{x['text']}[{x['start']:.2f}-{x['end']:.2f}]" for x in w))
EOF

echo "== TRANSISI / DIP (detik dengan perubahan frame besar)"
ffmpeg -v error -i assets/source.mp4 -vf scale=36:64,format=gray -f rawvideo - | python3 -c "
import sys
d=sys.stdin.buffer.read();n=36*64;fr=[d[i:i+n] for i in range(0,len(d),n)];fps=30
prev=-9
import subprocess
for i in range(1,len(fr)):
  s=sum(abs(a-b) for a,b in zip(fr[i],fr[i-1]))/n
  t=i/fps
  if s>12 and t-prev>0.6: print(f'{t:.2f}', end='  '); prev=t
print()" || true

echo "== PECI/RAMBUT TOP (px di kanvas 1080x1920) @ (x kiri, x kanan) per 0.5 s"
ffmpeg -v error -i assets/source.mp4 -vf fps=2,scale=108:192,format=gray -f rawvideo - | python3 -c "
import sys
W,H=108,192;d=sys.stdin.buffer.read();n=W*H;out=[]
for k in range(len(d)//n):
  f=d[k*n:(k+1)*n];top=None;xs=[]
  for y in range(H):
    row=[x for x in range(W) if f[y*W+x]<45]
    if len(row)>=6: top=y;xs=row;break
  out.append(f'{k/2:.1f}:{top*10 if top is not None else None}@{(min(xs)*10,max(xs)*10) if xs else \"\"}')
print('  '.join(out))"

rm -f "$OUT"/en_t_*.png
ffmpeg -v error -i assets/source.mp4 -vf "fps=1,scale=135:-1" "$OUT/en_t_%02d.png"
python3 - "$OUT" <<'EOF'
import sys,glob
from PIL import Image,ImageDraw
o=sys.argv[1];fs=sorted(glob.glob(f'{o}/en_t_*.png'));ims=[Image.open(f) for f in fs];w,h=ims[0].size
rows=(len(ims)+9)//10;sheet=Image.new('RGB',(w*10,h*rows))
for k,im in enumerate(ims):
  ImageDraw.Draw(im).text((3,3),str(k),fill=(255,0,0));sheet.paste(im,((k%10)*w,(k//10)*h))
sheet.save(f'{o}/en_persec.png');print('== LEMBAR FRAME PER DETIK:',f'{o}/en_persec.png')
EOF
