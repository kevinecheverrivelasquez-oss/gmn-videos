#!/bin/bash
# $1 = output, $2 = optional frame count limit
END=$(python3 -c "import json;print(json.load(open('timing.json'))['end'])")
LS=$(python3 -c "print(round($END-1.6,2))")
LIM=${2:+-frames:v $2}
# (23 dic) barridos: desenfoque horizontal en los cuadros en que la cámara gira rápido
BL=$(python3 -c "
import json,os
t=json.load(open('transiciones.json'))['trans'] if os.path.exists('transiciones.json') else []
b=[x['f']-1 for x in t if x['tipo']=='barrido']
f=lambda a,c:'+'.join('between(n,%d,%d)'%(x+a,x+c) for x in b)
print(('avgblur=sizeX=34:sizeY=1:enable=\\'%s\\',avgblur=sizeX=14:sizeY=1:enable=\\'%s\\','%(f(0,2),f(3,4))) if b else '')
")
ffmpeg -v error -y -framerate 30 -i frames/%04d.png -loop 1 -framerate 30 -i "$GMN_ASSETS/logo360.png" -i aud/final.wav \
 -filter_complex "[0:v]scale=1080:1920:flags=lanczos,${BL}unsharp=5:5:0.7,format=gbrp,split[a][b];[b]colorlevels=rimin=0.72:gimin=0.72:bimin=0.72,gblur=sigma=22[g];[a][g]blend=all_mode=screen:all_opacity=0.6,eq=saturation=1.1:contrast=1.05,vignette=PI/5[v];[1:v]format=rgba,fade=in:st=$LS:d=0.35:alpha=1[lg];[v][lg]overlay=(W-w)/2:780:enable='gte(t,$LS)':shortest=1,ass=subs.ass,format=yuv420p[out]" \
 -map "[out]" -map 2:a $LIM -c:v libx264 -preset slow -crf 18 -profile:v high -c:a aac -b:a 192k -movflags +faststart -shortest "$1"
