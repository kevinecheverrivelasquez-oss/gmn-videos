# Voces de Luna (ef_dora) y Tinto (em_santa) con Kokoro, en español latino (opción 1 que aprobó Kevin, 22 dic 2026).
# Cada frase sale limpia: sin retumbe, con presencia y al mismo volumen.
import json, os, numpy as np, soundfile as sf
from scipy import signal
from kokoro_onnx import Kokoro
MD = os.environ.get('GMN_MODELOS', os.path.dirname(os.path.abspath(__file__)) + '/modelos')
k = Kokoro(MD + '/kokoro-v1.0.int8.onnx', MD + '/voices-v1.0.bin')
LN = json.load(open('episodio.json'))['lineas']
V = {'L': ('ef_dora', 1.0), 'T': ('em_santa', 1.0)}
def limpia(a, sr):
    b, c = signal.butter(2, 80 / (sr / 2), 'high'); a = signal.lfilter(b, c, a)
    hi = min(6000, sr / 2 * 0.95); b, c = signal.butter(1, [2500 / (sr / 2), hi / (sr / 2)], 'band'); a = a + 0.25 * signal.lfilter(b, c, a)
    a = a / (np.sqrt(np.mean(a ** 2)) + 1e-9) * 0.1
    return (np.tanh(a * 2.2) / 2.2).astype(np.float32)
os.makedirs('aud', exist_ok=True); out = []
for i, l in enumerate(LN):
    v, sp = V[l['quien']]
    a, sr = k.create(l.get('dice', l['texto']), voice=v, speed=sp, lang='es-419')
    a = np.asarray(a, dtype=np.float32); idx = np.where(np.abs(a) > 0.01)[0]
    a = limpia(a[max(0, idx[0] - 600): idx[-1] + 1200], sr)
    sf.write(f'aud/v{i}.wav', a, sr); out.append(len(a) / sr); print(i, l['quien'], round(len(a) / sr, 2), l['texto'])
json.dump({'sr': sr, 'dur': out}, open('aud/voice.json', 'w'))
