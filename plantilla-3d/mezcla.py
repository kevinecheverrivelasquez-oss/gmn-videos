import json, numpy as np, soundfile as sf
from scipy import signal
T=json.load(open('timing.json')); st=T['starts']; du=T['durs']; L=T['lines']; END=T['end']; HITS=T.get('hits',[])
def ts(x):
    x=max(0,x); h=int(x//3600); m=int(x%3600//60); s=x%60
    return f"{h}:{m:02d}:{s:05.2f}"
COL={'L':'&HFF8CB4&','T':'&HFFE036&'}; NAME={'L':'LUNA','T':'TINTO'}
hdr="""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,Inter,56,&H00FFFFFF,&H00FFFFFF,&H00100808,&H80000000,-1,0,0,0,100,100,0,0,1,4,3,8,110,110,430,1
Style: Name,Inter,34,&H00FFFFFF,&H00FFFFFF,&H00100808,&H80000000,-1,0,0,0,100,100,4,0,1,3,2,8,110,110,375,1
Style: End,Inter,46,&H00FFFFFF,&H00FFFFFF,&H00100808,&H80000000,-1,0,0,0,100,100,2,0,1,3,2,8,80,80,1180,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
ev=[]
for i,(who,txt) in enumerate(L):
    a=st[i]-0.05; b=(st[i+1]-0.05) if i+1<len(L) else st[i]+du[i]+0.35
    pop="{\\fad(40,0)\\fscx80\\fscy80\\t(0,90,\\fscx114\\fscy114)\\t(90,190,\\fscx100\\fscy100)}"
    hi = T.get('pant', [False]*len(L))[i]   # tomas de pantalla: subtítulo arriba de la pantalla gigante
    pn = "\\an8\\pos(540,300)" if hi else ""; ps = "{\\an8\\pos(540,352)}" if hi else ""
    ev.append(f"Dialogue: 1,{ts(a)},{ts(b)},Name,,0,0,0,,{{{pn}\\fad(60,0)\\c{COL[who]}}}● {NAME[who]}")
    ev.append(f"Dialogue: 1,{ts(a)},{ts(b)},Sub,,0,0,0,,{pop}{ps}{txt}")
ev.append(f"Dialogue: 2,{ts(END-1.75)},{ts(END)},End,,0,0,0,,{{\\fad(300,0)\\c&HFFE036&}}@gol.de.media.noch")
open('subs.ass','w').write(hdr+"\n".join(ev)+"\n")
# audio
SR=44100; n=int(END*SR)
v,vsr=sf.read('aud/voices.wav'); v=signal.resample_poly(v,SR,vsr)[:n]; v=np.pad(v,(0,n-len(v)))
m,_=sf.read('aud/music.wav'); m=m[:n]; m=np.pad(m,((0,n-len(m)),(0,0)))
rng=np.random.default_rng(3)
def crowd(n):
    w=rng.standard_normal((n,2))
    b,a=signal.butter(2,[250/(SR/2),1600/(SR/2)],'band'); c=signal.lfilter(b,a,w,axis=0)
    lfo=1+0.25*np.sin(2*np.pi*0.17*np.arange(n)/SR)[:,None]
    return c*lfo
c=crowd(n); c/=np.max(np.abs(c))
env=np.full(n,0.10)
t=np.arange(n)/SR
for t0,amp in [(h+0.6,0.5) for h in HITS]:
    env+=amp*np.clip((t-t0+0.15)/0.15,0,1)*np.exp(-np.clip(t-t0,0,None)/1.6)
bb,aa=signal.butter(2,[400/(SR/2),3500/(SR/2)],'band'); cheer=signal.lfilter(bb,aa,rng.standard_normal((n,2)),axis=0); cheer/=np.max(np.abs(cheer))
crowdmix=c*env[:,None]*0.6+cheer*(env[:,None]-0.10)*0.5
# duck music under voice
# la música baja a ~28 % cuando hablan: sube rápido (60 ms) y vuelve despacio (350 ms) (22 dic 2026)
venv=np.abs(v); k=int(0.03*SR); venv=np.convolve(venv,np.ones(k)/k,'same'); g=np.clip(venv/0.015,0,1)
au=1-np.exp(-1/(0.06*SR)); ad=1-np.exp(-1/(0.35*SR))
s_=0.0; env_d=np.empty_like(g)
for i in range(n):
    x=g[i]; s_+=(au if x>s_ else ad)*(x-s_); env_d[i]=s_
duck=1-0.72*env_d
mix=m*0.32*duck[:,None]+crowdmix*0.22*(1-0.4*env_d[:,None])+np.stack([v,v],1)*1.15
# (23 dic) whoosh suave en cada barrido de cámara
import os
if os.path.exists('transiciones.json'):
    try:
        wh,wsr=sf.read(os.environ.get('GMN_ASSETS','.')+'/intro/whoosh.wav')
        if wh.ndim==1: wh=np.stack([wh,wh],1)
        if wsr!=SR: wh=signal.resample_poly(wh,SR,wsr,axis=0)
        wh=wh[:int(0.45*SR)]; wh=wh*np.linspace(1,0,len(wh))[:,None]**1.5; wh/=np.max(np.abs(wh))+1e-9
        for x in json.load(open('transiciones.json'))['trans']:
            if x['tipo']!='barrido': continue
            i0=int(((x['f']-1)/30-0.12)*SR)
            if i0<0 or i0>=n: continue
            seg=wh[:n-i0]; mix[i0:i0+len(seg)]+=seg*0.16
    except Exception as e: print('whoosh', e)
fo=int(0.6*SR); mix[-fo:]*=np.linspace(1,0,fo)[:,None]
mix/=np.max(np.abs(mix))/0.95
sf.write('aud/final.wav',mix,SR)
print('ok')
