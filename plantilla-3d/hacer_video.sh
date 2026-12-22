#!/bin/bash
# Uso: ./hacer_video.sh CARPETA_DEL_EPISODIO [rapida|normal]
#   La carpeta solo necesita episodio.json. Deja video.mp4 dentro de ella.
#   rapida = 40% de resolución y 6 muestras (más barato), normal = 55% y 10 (como el de Lucho).
set -e
P=$(cd "$(dirname "$0")" && pwd); export GMN_ASSETS="$P"; export GMN_MODELOS="$P/modelos"
cd "$1"; Q=${2:-rapida}
if [ "$Q" = normal ]; then PCT=55; SMP=10; else PCT=40; SMP=6; fi
mkdir -p aud frames scr
python3 "$P/voz.py"
python3 "$P/tiempos.py"
python3 "$P/pantallas.py"
END=$(python3 -c "import json;print(json.load(open('timing.json'))['end'])")
HITS=$(python3 -c "import json;print(','.join(['0']+[str(h) for h in json.load(open('timing.json'))['hits']]))")
python3 "$P/musica.py" aud/music.wav "$END" "$HITS"
cat "$P/escena_base.py" "$P/escena_ep.py" > escena.py
python3 escena.py $PCT $SMP > build.log 2>&1; grep BUILT build.log
N=$(python3 -c "import json;print(json.load(open('timing.json'))['frames'])")
J=${GMN_PROCESOS:-$(( $(nproc) / 2 ))}; [ "$J" -lt 1 ] && J=1
STEP=$(( (N + J - 1) / J )); PIDS=""
for k in $(seq 0 $((J-1))); do
  A=$(( k*STEP + 1 )); B=$(( (k+1)*STEP )); [ $B -gt $N ] && B=$N
  python3 "$P/render.py" $A $B > render_$k.log 2>&1 & PIDS="$PIDS $!"
done
for p in $PIDS; do wait $p; done
[ "$(find frames -size 0 | wc -l)" = 0 ] || { echo "faltan cuadros"; exit 1; }
python3 "$P/mezcla.py"
bash "$P/post.sh" video.mp4
echo "listo: $1/video.mp4"
