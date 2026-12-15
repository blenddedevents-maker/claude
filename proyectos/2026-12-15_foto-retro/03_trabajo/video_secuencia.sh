#!/bin/bash
# Video 9:16 con las tres fotos: zoom lento + fundidos + parpadeo de pelicula.
# Uso: video_secuencia.sh <carpeta_fotos> <salida.mp4>
set -e
D=$1; OUT=$2
DUR=4; XF=1; FPS=30; N=$((DUR*FPS))
kb() { # zoom lento centrado; $1 = frames
  local N=$1
  echo "scale=2160:3840:force_original_aspect_ratio=increase,crop=2160:3840,zoompan=z='1+0.08*on/$N':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=$N:s=1080x1920:fps=$FPS,setsar=1"
}
ffmpeg -y -loglevel error \
  -i "$D/01_separados.jpg" \
  -i "$D/02_juntos.jpg" \
  -i "$D/03_beso.jpg" \
  -filter_complex "
  [0]$(kb $N)[a];[1]$(kb $N)[b];[2]$(kb $(((DUR+1)*FPS)))[c];
  [a][b]xfade=transition=fade:duration=$XF:offset=$((DUR-XF))[ab];
  [ab][c]xfade=transition=fade:duration=$XF:offset=$((2*DUR-2*XF))[abc];
  [abc]eq=brightness='0.012*sin(t*23)+0.008*sin(t*7)':eval=frame,
       noise=alls=6:allf=t,
       fade=t=in:st=0:d=0.8,fade=t=out:st=$((3*DUR-2*XF)):d=1,format=yuv420p[v]" \
  -map "[v]" -r $FPS -c:v libx264 -crf 25 -preset slow -movflags +faststart "$OUT"
