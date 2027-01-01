import json,os,numpy as np,soundfile as sf
from scipy import signal
from kokoro_onnx import Kokoro
M=os.path.expanduser('~/g3d/modelos/');k=Kokoro(M+'kokoro-v1.0.int8.onnx',M+'voices-v1.0.bin')
# id, subtítulo, lo que dice, pausa después
L=[
('nada','Anoche, a las doce,|*no cambió nada.*','Anoche, a las doce, no cambió nada.',.45),
('casa','La misma casa.','La misma casa.',.15),
('prob','Los mismos problemas.','Los mismos problemas.',.15),
('esp','La misma persona|en el espejo.','La misma persona en el espejo.',.6),
('sil','Pero te entregaron algo,|en silencio:','Pero te entregaron algo, en silencio.',.25),
('365','*365 días*|sin usar.','Trescientos sesenta y cinco días, sin usar.',.8),
('todos','No los vas|a ganar todos.','No los vas a ganar todos.',.3),
('paso','Habrá días en que solo|puedas dar *un paso.*','Habrá días en que solo puedas dar un paso.',.55),
('cuenta','Ese paso|*también cuenta.*','Ese paso, también cuenta.',.8),
('suelta','Suelta lo que ya|pesó demasiado.','Suelta lo que ya pesó demasiado.',.4),
('llama','Llama a quien extrañas.','Llama a quien extrañas.',.4),
('miedo','Y empieza...|aunque sea *con miedo.*','Y empieza, aunque sea con miedo.',.8),
('ano','El año no te va|a cambiar a ti.','El año no te va a cambiar a ti.',.4),
('tu','Pero tú sí puedes|*cambiar el año.*','Pero tú, sí puedes cambiar el año.',.8),
('feliz','','Feliz dos mil veintisiete.',0)]
t=.15;out=[];S=[]
for id,sub,d,p in L:
    a,sr=k.create(d,voice='em_alex',speed=.93,lang='es-419');a=np.asarray(a,float)
    i=np.where(abs(a)>.01)[0];a=a[max(0,i[0]-400):i[-1]+1800]
    b,c=signal.butter(2,75/(sr/2),'high');a=signal.lfilter(b,c,a);a/=np.sqrt(np.mean(a**2));a=np.tanh(a*.22)/2.2
    f=300;a[:f]*=np.linspace(0,1,f);a[-900:]*=np.linspace(1,0,900)
    S.append((t,a));out.append(dict(id=id,sub=sub,t=round(t,3),d=round(len(a)/sr,3)));t+=len(a)/sr+p
T=round(t+3.2,2);v=np.zeros(int(T*sr))
for s,a in S:
    i=int(s*sr);v[i:i+len(a)]+=a
sf.write('voz.wav',v,sr);json.dump(dict(T=T,L=out),open('t.json','w'),ensure_ascii=False)
for o in out:print(o['id'],o['t'],o['d'])
print(T)
