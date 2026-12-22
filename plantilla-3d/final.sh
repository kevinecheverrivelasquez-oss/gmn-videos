#!/bin/bash
# Uso: ./final.sh CARPETA "TÍTULO EN MAYÚSCULAS" "ETIQUETA" SALIDA.mp4 ["EL CAFÉ|DE MEDIANOCHE"]
#   Toma CARPETA/video.mp4 (la parte 3D) y le pone delante la intro de Gol de Media Noche
#   (fondo violeta, título, escudo y tinto, balón, "EL CAFÉ DE MEDIANOCHE" y la etiqueta),
#   con la bandera de Colombia pasando como transición. La intro arranca ya armada: nada de negro.
#   Ejemplo: ./final.sh resultados/hoy "SANTA FE CAMPEÓN" "LIGA BETPLAY · Y 2 NOVEDADES MÁS" salida.mp4
set -e
P=$(cd "$(dirname "$0")" && pwd); I="$P/intro"
D=$(cd "$1" && pwd); TIT="$2"; SUB="$3"; OUT=$(realpath -m "$4"); SER="${5:-EL CAFÉ|DE MEDIANOCHE}"
W="$D/intro_tmp"; rm -rf "$W"; mkdir -p "$W/ia" "$W/tb"
cd "$W"
python3 -I "$I/intro.py" intro.mp4 --titulo "$TIT" --sub "$SUB" --serie "$SER"
ffmpeg -y -v error -i intro.mp4 -vf "select=gte(n\,99)" -vsync 0 ia/%02d.png
ffmpeg -y -v error -i "$D/video.mp4" -frames:v 9 tb/%02d.png
python3 -I "$I/trans.py"
ffmpeg -y -v error -i intro.mp4 -framerate 30 -i tr_%02d.png -i "$D/video.mp4" -i "$I/whoosh.wav" -filter_complex "[0:v]trim=end_frame=99,setpts=PTS-STARTPTS,format=yuv420p[a];[1:v]format=yuv420p,setsar=1[b];[2:v]trim=start_frame=9,setpts=PTS-STARTPTS,format=yuv420p[c];[a][b][c]concat=n=3:v=1:a=0[v];[0:a]aresample=44100,atrim=end=3.6,apad=whole_dur=3.6[x];[2:a]aresample=44100[y];[x][y]concat=n=2:v=0:a=1[ay];[3:a]adelay=3250|3250[wh];[ay][wh]amix=inputs=2:duration=first:normalize=0[au]" -map "[v]" -map "[au]" -r 30 -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -profile:v high -c:a aac -b:a 192k -movflags +faststart "$OUT"
cd "$D"; rm -rf "$W"
echo "listo: $OUT"
