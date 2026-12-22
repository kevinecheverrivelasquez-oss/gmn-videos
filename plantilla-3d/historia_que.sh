#!/bin/bash
# Uso: historia.sh FRAMES_DIR INI_MISTERIO INI_REVELA INI_CIERRE "PISTA1" "PISTA2" "NOMBRE" SALIDA.mp4
P=$(cd "$(dirname "$0")" && pwd); D=$1; F=$P/intro/assets/Anton-Regular.ttf; W=$P/intro/whoosh.wav; L=$P/logo360.png
T=$(mktemp -d); python3 $P/musica.py $T/m.wav 12 "0,4,8" >/dev/null
ffmpeg -v error -y \
 -framerate 30 -start_number $2 -i $D/%04d.png -framerate 30 -start_number $3 -i $D/%04d.png -framerate 30 -start_number $4 -i $D/%04d.png \
 -loop 1 -framerate 30 -i $L -i $T/m.wav -i $W \
 -filter_complex "\
[0:v]trim=end_frame=90,setpts=PTS-STARTPTS,scale=1080:1920:flags=lanczos,tpad=stop_mode=clone:stop_duration=2,trim=duration=4,crop=iw/1.4:ih/1.4,scale=1080:1920,gblur=sigma=38,eq=brightness=0.05:saturation=1.25,\
drawtext=fontfile=$F:text='¿ADIVINAS QUÉ ES?':fontsize=118:fontcolor=0x36E0FF:borderw=8:bordercolor=0x8B3DFF:x=(w-tw)/2:y=560,\
drawtext=fontfile=$F:text='$5':fontsize=70:fontcolor=white:borderw=6:bordercolor=black:x=(w-tw)/2:y=1180:alpha='if(lt(t,1),0,min(1,(t-1)/0.3))',\
drawtext=fontfile=$F:text='$6':fontsize=96:fontcolor=0x36E0FF:borderw=6:bordercolor=black:x=(w-tw)/2:y=1270:alpha='if(lt(t,1.4),0,min(1,(t-1.4)/0.3))',format=yuv420p,setsar=1[a];\
[1:v]trim=end_frame=92,setpts=PTS-STARTPTS,scale=1080:1920:flags=lanczos,tpad=stop_mode=clone:stop_duration=1,trim=duration=4,\
zoompan=z='1.35-0.0028*on':d=1:x='iw/2-(iw/zoom/2)':y='ih/2.4-(ih/zoom/2.4)':s=1080x1920:fps=30,eq=saturation=1.15:contrast=1.05,\
drawbox=c=white@1:t=fill:enable='lt(t,0.12)',\
drawtext=fontfile=$F:text='$7':fontsize=${9:-150}:fontcolor=white:borderw=10:bordercolor=0x8B3DFF:x=(w-tw)/2:y=300:alpha='min(1,t/0.15)',format=yuv420p,setsar=1[b];\
[2:v]trim=end_frame=120,setpts=PTS-STARTPTS,scale=1080:1920:flags=lanczos,eq=saturation=1.1,drawbox=y=0:w=iw:h=760:c=black@0.35:t=fill,\
drawtext=fontfile=$F:text='HOY 7 P.M.':fontsize=170:fontcolor=0x36E0FF:borderw=10:bordercolor=0x8B3DFF:x=(w-tw)/2:y=170:alpha='min(1,t/0.2)',\
drawtext=fontfile=$F:text='EN NUESTRO PERFIL':fontsize=84:fontcolor=white:borderw=6:bordercolor=black:x=(w-tw)/2:y=390:alpha='if(lt(t,0.3),0,min(1,(t-0.3)/0.3))',format=yuv420p,setsar=1[c0];\
[3:v]scale=200:-1,format=rgba,fade=in:st=0.5:d=0.4:alpha=1[lg];[c0][lg]overlay=(W-w)/2:520:shortest=1[c];\
[a][b][c]concat=n=3:v=1:a=0[v];\
[5:a]adelay=3850|3850,volume=0.9[w];[4:a]volume=0.95[m];[m][w]amix=inputs=2:normalize=0,atrim=duration=12,afade=out:st=11.4:d=0.6[au]" \
 -map "[v]" -map "[au]" -c:v libx264 -preset medium -crf 19 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart "$8"
rm -rf $T
