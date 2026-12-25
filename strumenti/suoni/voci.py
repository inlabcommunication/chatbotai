# Voci: battute di strada e annunci della radio. Si lancia con il Python di /opt/lavoro/voce; scrive wav in /opt/lavoro/suoni/voci/fatte.
import sys, json, os, subprocess, numpy as np, onnxruntime as ort
from pathlib import Path
import piper_tts; from piper_tts import PiperVoice; from piper_tts.config import SynthesisConfig; from piper_tts.phonemize_espeak import EspeakPhonemizer
V = '/opt/lavoro/suoni/voci/'; U = V + 'fatte/'; os.makedirs(U, exist_ok=True)
voc = json.load(open(V + 'k_tokenizer.json'))['model']['vocab']; ses = ort.InferenceSession(V + 'k_model_quantized.onnx'); fon = EspeakPhonemizer(Path(os.path.dirname(piper_tts.__file__)) / 'espeak-ng-data')
stile = {n: np.fromfile(f'{V}k_{n}.bin', np.float32).reshape(-1, 1, 256) for n in ('im_nicola', 'if_sara')}
def kokoro(voce, t, vel=1.0):
    f = ' '.join(''.join(s) for s in fon.phonemize('it', t)).replace('ʣ', 'dz').replace('ʦ', 'ts'); ids = [voc[c] for c in f if c in voc][:500]
    nomi = [i.name for i in ses.get_inputs()]; x = ses.run(None, {nomi[0]: np.array([[0, *ids, 0]], np.int64), nomi[1]: stile[voce][min(len(ids), 509)], nomi[2]: np.array([vel], np.float32)})[0].reshape(-1); return x, 24000
pip = {}
def piper(voce, t, vel=1.0):
    if voce not in pip: pip[voce] = PiperVoice.load(f'/opt/lavoro/voci/it_IT-{voce}-medium.onnx')
    c = list(pip[voce].synthesize(t, SynthesisConfig(length_scale=1 / vel, noise_scale=.6))); return np.concatenate([k.audio_float_array for k in c]), c[0].sample_rate
# parlanti: m1, m2 (piu grave), f1, f2, f3. tono = cambio di altezza ottenuto ricampionando
CHI = {'m1': (kokoro, 'im_nicola', 1), 'm2': (kokoro, 'im_nicola', .89), 'm3': (kokoro, 'im_nicola', 1.07), 'f1': (kokoro, 'if_sara', 1), 'f2': (piper, 'paola', 1), 'f3': (piper, 'serena', 1)}
def di(nome, chi, testo, vel=1.0):
    f, v, tono = CHI[chi]; x, sr = f(v, testo, vel / tono); x = np.asarray(x, np.float32); x = x / (abs(x).max() + 1e-9) * .9
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(int(sr * tono)), '-ac', '1', '-i', '-', '-ar', '32000', f'{U}{nome}.wav'], input=x.tobytes(), check=True)
FRASI = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'frasi.json')))
if __name__ == '__main__':
    solo = sys.argv[1:]
    for gr, L in FRASI.items():
        for i, (chi, testo, *vel) in enumerate(L):
            n = f'{gr}_{i}' ;
            if not solo or gr in solo: di(n, chi, testo, vel[0] if vel else 1.0)
