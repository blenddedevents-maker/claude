#!/usr/bin/env bash
# Uso: audio.sh <video_original> <video_sin_audio> <salida>
# Audio original hasta 16.8 s + cola de 3.7 s: música del hueco sin voz (4.45-6.0 s) repetida,
# "ahogada" con paso bajo (como el difuminado) y fundido; más un whoosh al salir el cartel.
set -e
TMP=$(mktemp -d)
ffmpeg -v error -y -i "$1" -ss 4.45 -t 1.55 -vn -ar 48000 -ac 2 "$TMP/m.wav"
ffmpeg -v error -y -i "$TMP/m.wav" -i "$TMP/m.wav" -i "$TMP/m.wav" -filter_complex \
  "[0:a][1:a]acrossfade=d=0.3[a];[a][2:a]acrossfade=d=0.3,lowpass=f=900,lowpass=f=900,volume=1.4,afade=t=out:st=2.4:d=1.5" \
  "$TMP/cola.wav"
ffmpeg -v error -y -i "$2" -i "$1" -i "$TMP/cola.wav" -filter_complex "
[1:a]atrim=0:16.8,asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo[orig];
[orig][2:a]acrossfade=d=0.25:c1=tri:c2=tri[mus];
anoisesrc=d=0.9:c=pink:a=0.5:r=48000,highpass=f=500,lowpass=f=6000,afade=t=in:d=0.55:curve=exp,afade=t=out:st=0.55:d=0.35,volume=0.35,adelay=16000|16000,aformat=channel_layouts=stereo[wh];
[mus][wh]amix=inputs=2:duration=first:normalize=0,atrim=0:20.5[a]" \
  -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -movflags +faststart "$3"
rm -rf "$TMP"
