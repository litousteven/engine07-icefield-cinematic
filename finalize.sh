#!/bin/sh
set -eu
test "$(find negative -maxdepth 1 -name 'f*.exr' | wc -l | tr -d ' ')" = 432
./py - <<'PY'
import glob,re
x={int(re.search(r'f(\d+)\.exr$',s).group(1)) for s in glob.glob('negative/f*.exr')}
assert x==set(range(1,433)), (len(x),sorted(set(range(1,433))-x))
print('Continuous EXR sequence verified: frames 1–432')
PY
for f in 1 28 80 120 121 126 180 216 240 241 260 280 285 286 287 288 291 292 300 336 415 432; do ./py -c "from grade import process; import subprocess as s; a=process($f,'negative/f$(printf '%04d' "$f").exr'); assert a.shape==(804,1920,3); s.run(['./ff','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x804','-i','-','-vf','scale=960:402','review/key$(printf '%04d' "$f").png'],input=a.tobytes(),check=True)"; done
./py final.py 1 432 Engine07_picture.mp4 > review/encode.log 2>&1
./ff -y -i Engine07_picture.mp4 -i Ignition.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart Ignition_Final.mp4 > review/mux.log 2>&1
./ff -v error -i Ignition_Final.mp4 -f null -
./ff -hide_banner -i Ignition_Final.mp4 2>&1 | grep -E 'Duration:|Stream #0:0|Stream #0:1'
