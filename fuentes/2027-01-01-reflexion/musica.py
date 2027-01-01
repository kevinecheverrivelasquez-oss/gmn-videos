import json,numpy as np,soundfile as sf
from scipy import signal
J=json.load(open('t.json'));T=J['T'];C={l['id']:l['t'] for l in J['L']};SR=44100;N=int(T*SR);rg=np.random.default_rng(4)
dry=np.zeros((N+SR*6,2));t_=lambda d:np.arange(int(d*SR))/SR
hz=lambda m:440*2**((m-69)/12)
def put(s,t,g=1,pan=0):
    i=int(max(0,t)*SR)
    if i>=N:return
    dry[i:i+len(s),0]+=s*g*np.sqrt((1-pan)/2);dry[i:i+len(s),1]+=s*g*np.sqrt((1+pan)/2)
def piano(m,d=3.5,v=.5):
    t=t_(d);f=hz(m);s=sum(np.sin(2*np.pi*f*k*np.sqrt(1+.0004*k*k)*t+k)*(v**(.5*(k-1)))/k**1.5*np.exp(-t*(.7+.45*k)*(f/260)**.4) for k in range(1,8))
    s+=rg.standard_normal(len(t))*np.exp(-t*90)*.03;s*=np.minimum(1,t/.006);s[-3000:]*=np.linspace(1,0,3000);return s*v
def pad(ms,d,b):
    t=t_(d);o=0
    for m in ms:
        for c in(-.06,.05):
            f=hz(m+c);o=o+sum(np.sin(2*np.pi*f*k*t+m*k)*b**(k-1)/k for k in range(1,7))
    a=np.minimum(1,t/1.6)*np.minimum(1,(d-t)/1.6);return o*a/len(ms)
# compás de 2.9 s; Re mayor: empieza en menor, termina abierto
B=2.9;P=[[47,54,62,66],[43,50,59,66],[47,54,62,64],[43,50,59,62],[45,52,61,64],[47,54,62,66],[43,50,59,66],[50,57,62,66],[45,52,61,64],[43,50,59,66],[45,57,61,64],[43,55,59,66],[50,57,62,66],[50,57,62,69]]
mel=[[78],[74],[76,74],[71],[73,76],[74,73],[71],[78,81],[76,73],[74,78],[76,81],[78,83],[81,86],[86]]
for i,c in enumerate(P):
    t0=i*B;e=.25+.75*np.clip((t0-12)/22,0,1)
    if t0>T:break
    put(pad([c[0],c[1],c[2]+(12 if i>8 else 0),c[3]],B+1.7,.25+.3*e),t0-.3,.05+.07*e,-.2 if i%2 else .2)
    pat=[0,1,2,3,2,1] if 4<i<12 else([0,2,3] if i<12 else [0,1,2,3])
    for n,k in enumerate(pat):put(piano(c[k]+(12 if k else 0),3.4,.3+.25*e),t0+n*B/len(pat) if i<12 else t0+n*.11,.2+.1*e,(k-1.5)*.25)
    for n,m in enumerate(mel[i]):put(piano(m,3.8,.35+.25*e),t0+n*B/2+.02,.22+.12*e,.15)
    if e>.55:
        t=t_(B+.4);put(np.sin(2*np.pi*hz(c[0]-12)*t)*np.minimum(1,t/.1)*np.exp(-t*.5),t0,.16*e)
def band(x,lo,hi):
    b,a=signal.butter(2,[lo/(SR/2),hi/(SR/2)],'band');return signal.lfilter(b,a,x)
# pólvora lejana, sincronizada con los cuadros
for a,g,p in[(0,.5,0),(.35,.55,.1),(1,.3,-.5),(1.35,.4,.5)]:
    t=t_(1.6);put(np.sin(2*np.pi*(44+40*np.exp(-t*20))*t)*np.exp(-t*5)+band(rg.standard_normal(len(t)),300,2200)*np.exp(-t*5)*.5,a,g*.5,p)
    cr=(rg.random(len(t))>.9985)*rg.standard_normal(len(t))*np.exp(-t*2);put(band(cr,1800,7000),a+.3,g*.6,p)
# destellos: estrellas que forman el año y la que baja
for i,m in enumerate([74,78,81,85,86,90,93,98]):put(piano(m,2,.25),9.3+i*.17,.09,(i%3-1)*.5)
for i,m in enumerate([98,93,90,86]):put(piano(m,2.4,.3),13.65+i*.17,.14,.3-.2*i)
ir=rg.standard_normal((int(2.8*SR),2))*np.exp(-np.arange(int(2.8*SR))/SR*2.3)[:,None]
ir=np.stack([band(ir[:,c],180,5200) for c in(0,1)],1);ir/=np.sqrt((ir**2).sum(0))
wet=np.stack([signal.fftconvolve(dry[:,c],ir[:,c])[:N] for c in(0,1)],1);m=dry[:N]+wet*.45
# viento y lluvia
t=np.arange(N)/SR;S=lambda a,b:np.clip((t-a)/(b-a),0,1);st=S(16.4,17.4)*(1-S(19.8,21.6))
n=rg.standard_normal((N,2))
w=np.stack([band(n[:,c],160,700) for c in(0,1)],1);ra=np.stack([band(n[:,c],1500,8000) for c in(0,1)],1)
m/=np.abs(m).max();m=m*.62+w*(.012+.07*st*(1+.4*np.sin(t*2.1)))[:,None]+ra*(.022*st)[:,None]
v,vs=sf.read('voz.wav');v=signal.resample_poly(v,147,80) if vs==24000 else 1/0;v=np.pad(v,(0,max(0,N-len(v))))[:N]
e=np.clip(signal.filtfilt(*signal.butter(1,2.2/(SR/2)),np.abs(v))/.05,0,1)
vr=signal.fftconvolve(v,ir[:,0])[:N]*.05
x=m*(1-.5*e)[:,None]+np.stack([v,v],1)*1.35+vr[:,None];x[-int(1.1*SR):]*=np.linspace(1,0,int(1.1*SR))[:,None]**1.4
sf.write('mix.wav',x/np.abs(x).max()*.9,SR)
q=e>.6;print('voz/música dB',20*np.log10(np.sqrt((v[q]**2).mean())*1.35/np.sqrt(((m*(1-.5*e)[:,None])[q]**2).mean())))
