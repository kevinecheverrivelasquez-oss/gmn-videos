# Voces de Luna (ef_dora) y Tinto (em_alex) con Kokoro, en español latino.
import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
MD = os.environ.get('GMN_MODELOS', os.path.dirname(os.path.abspath(__file__)) + '/modelos')
k = Kokoro(MD + '/kokoro-v1.0.int8.onnx', MD + '/voices-v1.0.bin')
LN = json.load(open('episodio.json'))['lineas']
V = {'L': ('ef_dora', 1.08), 'T': ('em_alex', 1.12)}
os.makedirs('aud', exist_ok=True); out = []
for i, l in enumerate(LN):
    v, sp = V[l['quien']]
    a, sr = k.create(l.get('dice', l['texto']), voice=v, speed=sp, lang='es-419')
    a = np.asarray(a, dtype=np.float32); idx = np.where(np.abs(a) > 0.01)[0]
    a = a[max(0, idx[0] - 600): idx[-1] + 1200]
    sf.write(f'aud/v{i}.wav', a, sr); out.append(len(a) / sr); print(i, l['quien'], round(len(a) / sr, 2), l['texto'])
json.dump({'sr': sr, 'dur': out}, open('aud/voice.json', 'w'))
