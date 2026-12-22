# Coloca las voces en la línea de tiempo y saca la boca cuadro por cuadro.
import json, numpy as np, soundfile as sf
FPS = 30
LN = json.load(open('episodio.json'))['lineas']; vj = json.load(open('aud/voice.json'))
t = 0.2; starts = []
for i, d in enumerate(vj['dur']):
    starts.append(t); t += d + (0.45 if LN[i].get('pantalla') else 0.26)
end = t + 1.6; N = int(end * FPS) + 1
mouth = {'L': np.zeros(N), 'T': np.zeros(N)}; mix = np.zeros(int(end * 24000) + 24000)
for i, l in enumerate(LN):
    a, sr = sf.read(f'aud/v{i}.wav'); s0 = int(starts[i] * sr); mix[s0:s0 + len(a)] += a; hop = sr // FPS
    for k in range(len(a) // hop):
        f = int(starts[i] * FPS) + k
        if f < N: mouth[l['quien']][f] = np.sqrt(np.mean(a[k * hop:(k + 1) * hop] ** 2))
for w in mouth:
    m = np.clip(mouth[w] / 0.08, 0, 1); mouth[w] = np.convolve(m, [0.25, 0.5, 0.25], 'same')
sf.write('aud/voices.wav', mix[:int(end * sr)], sr)
json.dump({'fps': FPS, 'starts': starts, 'durs': vj['dur'], 'end': end, 'frames': N,
           'mouth': {w: [round(float(x), 3) for x in mouth[w]] for w in mouth},
           'lines': [[l['quien'], l['texto']] for l in LN],
           'pant': [bool(l.get('pantalla')) for l in LN],
           'hits': [round(starts[i], 2) for i, l in enumerate(LN) if l.get('pantalla')]}, open('timing.json', 'w'))
print('frames', N, 'duracion', round(end, 2))
