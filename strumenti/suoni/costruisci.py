# Dai grezzi (FSD50K, solo CC0 e CC-BY) ai file del gioco: risorse/suoni/*.mp3 + indice.json + crediti/suoni.json.
# Ogni file comincia con uno schiocco a 0,1 s: il gioco lo cerca e corregge il ritardo che ogni browser aggiunge agli mp3.
import sys, json, os, subprocess, glob, re, numpy as np
sys.path.insert(0, '/opt/lavoro/suoni/script')
from cerca import I, ok; from foglio import leggi
from scipy.signal import butter, sosfilt, welch, resample_poly
from scipy.io import wavfile
SR = 32000; D = '/opt/lavoro/suoni/'; G = os.path.abspath(os.path.dirname(os.path.abspath(__file__)) + '/../..') + '/'; O = G + 'risorse/suoni/'; R = np.random.default_rng(5); usati = {}
def L(i, a=0, b=None, uso=''):
    assert ok(I[str(i)]), i; usati.setdefault(str(i), set()).add(uso or 'effetti'); x = leggi(f'{D}grezzi/{i}.wav', SR).astype(float); return x[int(a * SR):int(b * SR) if b else None]
def fil(x, tipo, f, o=2): return sosfilt(butter(o, f, tipo, fs=SR, output='sos'), x)
def picco(x, db=-3): return x / (abs(x).max() + 1e-9) * 10 ** (db / 20)
def forza(x, db=-20, tetto=-1.5):
    """volume medio (sulla parte che si sente) uguale per tutti, senza tosare"""
    e = np.sqrt(np.convolve(x ** 2, np.ones(800) / 800, 'same')); y = x * 10 ** (db / 20) / (np.sqrt((e[e > e.max() * .25] ** 2).mean()) + 1e-9); t = 10 ** (tetto / 20); return np.where(abs(y) > t * .7, np.sign(y) * (t * .7 + t * .3 * np.tanh((abs(y) - t * .7) / (t * .3))), y)
def bordi(x, a=.003, b=.05): x = x.copy(); n = max(1, int(a * SR)); m = min(len(x), max(1, int(b * SR))); x[:n] *= np.linspace(0, 1, n); x[-m:] *= np.linspace(1, 0, m) ** 1.5; return x
def tono(x, k): n = int(len(x) / k); return np.interp(np.arange(n) * k, np.arange(len(x)), x)
def inizio(x, soglia=.12): e = abs(x); return max(0, int(np.argmax(e > e.max() * soglia)) - int(.004 * SR))
def colpi(i, n, d, sep=.3, hp=70, uso=''):
    """i colpi singoli piu netti di una registrazione (passi, pugni)"""
    x = fil(L(i, uso=uso), 'high', hp); e = np.convolve(abs(x), np.ones(320) / 320, 'same'); r = []; e2 = e.copy()
    while len(r) < n and e2.max() > e.max() * .3:
        k = int(e2.argmax()); a = max(0, k - int(.12 * SR)); z = e[a:k + 1]; s = a + int(len(z) - np.argmax(z[::-1] < z.max() * .12)) if (z < z.max() * .12).any() else a; e2[max(0, k - int(sep * SR)):k + int(sep * SR)] = 0; s = max(0, s - 100); y = x[s:s + int(d * SR)]
        if len(y) > d * SR * .7: r.append(bordi(y, .002, d * .5))
    return r
def giro(x, d, f=.4):
    """giro continuo di d secondi: la coda sfuma nella testa"""
    n, m = int(d * SR), int(f * SR); assert len(x) >= n + m, (len(x) / SR, d + f); y = x[:n].copy(); t = np.linspace(0, 1, m); y[:m] = x[:m] * np.sqrt(t) + x[n:n + m] * np.sqrt(1 - t); return y
def somma(*a): n = max(len(x) for x in a); o = np.zeros(n); [o.__setitem__(slice(0, len(x)), o[:len(x)] + x) for x in a]; return o

def corpo(x, g=1.4):
    """armoniche e medi in piu: i colpi bassi si devono sentire anche dal telefono"""
    y = x / (abs(x).max() + 1e-9); a = fil(np.tanh(5 * y), 'band', [220, 2600]); return .8 * fil(y, 'high', 65) + g * a * .6
def finche(x): e = np.convolve(abs(x), np.ones(960) / 960, 'same'); w = np.where(e > e.max() * .012)[0]; return x[:w[-1] + 400]
EFF = {}; CIC = {}; MOT = {}; VOC = {}
def eff(nome, L_, db=-20, hp=50): EFF[nome] = [forza(bordi(finche(fil(x[inizio(x):], 'high', hp))), db) for x in (L_ if isinstance(L_, list) else [L_])]
def ciclo(nome, x, db=-20): CIC[nome] = forza(x, db)

def effetti():
    P = 'passi'
    eff('passo_pietra', colpi(431902, 4, .26, uso=P) + [L(76187, uso=P)], -21); eff('passo_asfalto', colpi(348752, 2, .24, uso=P) + colpi(72030, 3, .24, uso=P), -22)
    eff('passo_erba', colpi(85603, 4, .34, .35, 150, P) + [L(9907, uso=P)], -24); eff('passo_terra', colpi(403164, 5, .32, uso=P), -21); eff('passo_interno', colpi(412785, 4, .28, uso=P) + colpi(386879, 1, .3, uso=P), -22)
    fr = fil(L(389690), 'high', 200); eff('vuoto', [tono(fr, .55), tono(fr, .7), tono(fr, .48)], -23, 120); eff('salto', somma(picco(tono(fr[int(.4 * SR):], .38), -10), picco(L(280205, 0, .3), -14)), -26); eff('atterra', somma(picco(L(133282, .06, .6), -4), picco(colpi(403164, 1, .3)[0], -8)), -18)
    pu = L(348243, 0, .22); pg = colpi(413292, 4, .2, .5); eff('pugno', [somma(picco(corpo(tono(pu, k)), -3), picco(p, -5)) for k, p in zip((1, .88, 1.1, .95), pg)], -15); eff('calcio', [somma(picco(corpo(L(348244, 0, .3)), -2), picco(L(389665, .4, .9), -5)), somma(picco(corpo(tono(pu, .72)), -3), picco(corpo(L(377157, .03, .4)), -7))], -14); eff('parata', [tono(p, .8) for p in colpi(175345, 2, .22, .6)], -18)
    eff('corpo', [corpo(L(346693, .85, 1.7)), L(187136, .3, 1), corpo(L(346695))], -17); eff('investito', somma(picco(corpo(L(346695, 0, .8)), -2), picco(tono(L(315728, .28, 1.1), .75), -5)), -13)
    eff('monete', [L(63520, .1, 1.1), L(322561, 1.8, 2.9), L(63523)], -23); eff('notifica', L(352661), -24); eff('messaggio', tono(L(352661, 0, 1), 1.33), -25); eff('allarme', tono(L(352659, 0, 2.2), 1.9), -23); eff('tasto', L(414763), -28)
    eff('portiera_apre', [L(315729, .3, 1.1), L(242815, .5, 1.1)], -21); eff('portiera_chiude', [L(335092, .45, 1.2), L(184896, .06, .8), L(315728, .55, 1.5)], -17)
    c = L(377295, uso='cambio'); eff('cambio', colpi(377295, 3, .2, .4), -27); eff('freno_mano', L(173007), -25); eff('rifornimento', L(200974, .2, .9), -26)
    eff('accende_auto', L(176638, 6.4, 8.2), -19); eff('accende_sportiva', somma(L(113209, 0, 1.6)), -17); eff('accende_furgone', L(253614), -19); eff('accende_moto', L(343688, .1, 1.5), -19); eff('non_parte', corpo(fil(L(362942, 9.3, 10.7), 'high', 110), 1.6), -20, 90)
    eff('clacson_utilitaria', L(19026, .03, .6), -17); eff('clacson_media', L(371833, .05, .85), -17); eff('clacson_vecchia', L(239031, .62, 1.05), -17); eff('clacson_sportiva', L(425496, .15, 1.15), -17); eff('clacson_furgone', tono(L(371833, .05, .7), .8), -16); eff('clacson_vespa', bordi(fil(tono(L(178402, .1, .9), 1.25), 'high', 400)), -19); t = np.arange(int(1.3 * SR)) / SR; eff('campanello', sum(np.sin(2 * np.pi * f * t) * np.exp(-t / d) for f, d in ((2380, .35), (4710, .2), (6950, .1))) + np.roll(sum(np.sin(2 * np.pi * f * t) * np.exp(-t / d) for f, d in ((2380, .35), (4710, .2))), int(.13 * SR)) * (t > .13), -24)
    lam = picco(tono(L(315728, .5, 1.3), .85), -3); pla = picco(L(249873, .08, .5), -9); eff('urto_lieve', [somma(lam, pla), somma(tono(lam, 1.2), tono(pla, .8))], -17); eff('urto_medio', [somma(tono(lam, .75), picco(L(92019, .8, 2), -6)), somma(tono(lam, .9), picco(L(367624, .04, .7), -8), pla)], -14); eff('urto_forte', [somma(picco(L(420356), -2), tono(lam, .65)), somma(picco(L(95078, 0, 3.2), -3), picco(L(420356, 0, 1.4), -8))], -12)
    eff('vetro', [L(245167, .36, 1.6), L(216279, .5, 1.5), L(344272, .5, 2.2)], -21, 200); eff('cassetta', [somma(picco(L(349196, 0, .5), -3), pla), picco(L(322923, .3, 1.2), -3)], -19)
    eff('campana', L(394657, .95, 3.5), -20); eff('abbaio', [L(118961), L(328729, .1, .6), L(348332, 0, .9)], -22); eff('tazzina', [L(60475, .75, 1), L(60475, 0, .15), L(68679, 0, .7), L(212633)], -24, 200); eff('tazzine_giro', L(376862, .6, 2.4), -27, 200); eff('ali', L(24639, 0, 1.4), -24, 120)
    eff('grido_f', [L(219653), L(219663, 0, 1.2)], -20); eff('sussulto_f', L(333267, .04, .5), -20); eff('sussulto_m', [L(219895), L(344407, .15, .6), L(219904)], -20)
    # gomme, strada, vento: giri continui
    ciclo('sgomma', giro(fil(L(217542, .45, 2.05), 'high', 250), 1.2, .38), -17); ciclo('stride', giro(fil(L(71737, 5.5, 7.6), 'high', 250), 1.6, .45), -17)
    n = int(3 * SR); r = R.normal(0, 1, 2 * n); ciclo('rotolo', giro(fil(fil(r, 'low', 700, 1), 'high', 60) + .15 * fil(r, 'band', [900, 2500]), 2.2), -20); g = r * 0; k = R.integers(0, len(r), 2600); g[k] = R.normal(0, 1, 2600) ** 3; ciclo('ghiaia', giro(fil(g, 'band', [500, 5000]) + .1 * fil(r, 'band', [150, 900]), 2.4), -21); ciclo('aria', giro(fil(r, 'band', [250, 1400], 1), 2.3), -22)
    # sirena a due toni, sintetizzata
    q = .75; t = np.arange(int(3 * SR)) / SR; f = np.where((t // q) % 2 == 0, 466., 622.); fa = np.cumsum(f) / SR; s = np.tanh(2.2 * np.sin(2 * np.pi * fa) + .8 * np.sin(4 * np.pi * fa)); s = fil(np.tile(s, 2), 'band', [380, 3200])[len(s):]; ciclo('sirena', s * (.35 + .65 * np.minimum(1, np.minimum(t % q, q - t % q) / .02)), -16)

def ambienti():
    A = 'ambiente'
    ciclo('amb_paese', giro(somma(picco(fil(L(51095, 1, 12.6, A), 'high', 900), -8), picco(fil(L(17510, 1, 12.6, A), 'low', 2500), -12)), 11), -25)
    ciclo('amb_rondoni', giro(fil(L(395629, 2.2, 13, A), 'high', 1200), 10), -26); ciclo('amb_piazza', giro(fil(L(244947, .5, 12, A), 'band', [180, 5000]), 10.8), -25); ciclo('amb_bar', giro(fil(L(17118, .5, 13.5, A), 'high', 90), 12.4), -23)
    ciclo('amb_cicale', giro(fil(L(126741, 2, 11, A), 'high', 500), 8.2), -24); ciclo('amb_grilli', giro(fil(L(253645, .5, 12.3, A), 'high', 1500), 11.2), -26); ciclo('amb_vento', giro(fil(L(209443, .3, 12, A), 'high', 50) + 1.2 * fil(L(400992, .5, 10.7, A)[:int(9.8 * SR)].copy() if 0 else np.pad(L(400992, .5, 10.5, A), (0, 60000))[:int(11.7 * SR)], 'high', 80) * .25, 10.5), -23); ciclo('amb_fontana', giro(L(156969, 2, 7, A), 4.4), -25)

def minfase(pezzi, sposta=1., n=4096):
    """risposta a fase minima col colore (inviluppo liscio) di una registrazione vera"""
    P = 0
    for x in pezzi: f, p = welch(x / x.std(), SR, nperseg=n); P = P + p
    ff = np.arange(len(P)) * SR / n; S = np.log(P + 1e-12); o = np.zeros_like(S)
    for k in range(len(S)): w = max(3, int(k * .16)) + 3; a, b = max(0, k - w), min(len(S), k + w + 1); o[k] = np.log(np.exp(S[a:b]).mean())
    o = np.interp(ff / sposta, ff, o) * .5; o = o - np.where(ff < 35, (35 - ff) * .12, 0); c = np.fft.irfft(o); w = np.zeros(n); w[0] = 1; w[1:n // 2] = 2; w[n // 2] = 1; h = np.fft.irfft(np.exp(np.fft.rfft(c * w))); h *= np.concatenate([np.ones(n // 2), np.linspace(1, 0, n - n // 2) ** 2]); return h / np.sqrt((h ** 2).sum())
def motore(h, f, schema, sec=1.6, sporco=.35, amp=.12, lento=1.):
    """scoppi a frequenza f col ritmo dei cilindri (schema = [(istante 0..1 nel ciclo, forza)]) passati nel colore vero. Tondo."""
    m = len(schema); ciclo_s = m / f; nc = max(2, round(sec / ciclo_s)); n = int(round(nc * ciclo_s * SR)); x = np.zeros(n); rum = R.normal(0, 1, n); inv = np.zeros(n); d = max(6, int(.18 * SR / f)); fo = np.exp(-np.arange(d * 5) / d); imp = np.array([.35, 1, .55, -.4, -.3, -.12]) if lento == 1 else np.hanning(int(11 * lento))
    for c in range(nc):
        for q, a in schema:
            i = int((c + q + R.normal(0, .0035)) / nc * n) % n; g = a * (1 + R.normal(0, amp)); ix = (i + np.arange(len(imp))) % n; x[ix] += imp * g; iy = (i + np.arange(len(fo))) % n; inv[iy] += fo * g
    x /= x.std(); r = rum * inv; r /= r.std(); y = np.fft.irfft(np.fft.rfft(x + sporco * r) * np.fft.rfft(np.pad(h, (0, max(0, n - len(h))))[:n]), n); y = np.tanh(y / y.std() * .45); return y, nc * m / n * SR
def motori():
    M = 'motori'; pari = lambda *a: [(k / len(a), v) for k, v in enumerate(a)]
    cl = dict(
        utilitaria=([L(370320, .3, 5, M)], [L(370319, 6.8, 8.8, M), L(370319, 1, 2.8, M)], pari(1, .86, .95, .8), (27.5, 52, 95, 165), .32),
        sportiva=([L(113184, 0, .9, M), L(113216, 5, 9, M)], [L(113180, .2, 2.4, M), L(113180, 4, 7.6, M)], pari(1, .7, .92, .8, .97, .72, .9, .84), (62, 105, 185, 310), .26),
        furgone=([L(425861, 5.9, 7.6, M)], [L(425861, 6, 7.7, M), L(401555, 0, 2.6, M)], pari(1, .9, .97, .84), (25, 45, 78, 128), .6),
        custom=([L(432304, .5, 10, M), L(353979, 3, 5, M)], [L(406386, 4.2, 6, M), L(353980, 1, 3, M)], [(0, 1), (.4375, .85)], (15, 28, 52, 88), .3),
        scooter=([L(97159, 1.6, 3, M)], [L(6989, 8, 9.6, M), L(97159, 3.2, 4.4, M)], [(0, 1), (.5, .93)], (26, 48, 84, 138), .5))
    for nome, (basso, alto, sch, ff, sp) in cl.items():
        hb, ha = minfase(basso), minfase(alto); MOT[nome] = []
        for k, f in enumerate(ff):
            a = min(1, k / 2); y, fv = motore(hb * (1 - a) + ha * a, f, sch, 1.7 if k else 2.6, sp * (1.15 - .15 * k), .16 - .035 * k); c = f'mot_{nome}_{k}'
            if nome == 'utilitaria' and k == 0: v = giro(L(349171, .5, 6.4, M), 4, .5); y = .5 * v / v.std() + .9 * (lambda z: z / z.std())(np.interp(np.linspace(0, 1, len(v)), np.linspace(0, 1, len(q0 := motore(ha, 27.5, sch, 4, .5, .16)[0])), q0)); fv = 27.5 # minimo registrato dal vero, piu la voce dello scarico
            y = y / y.std() + dict(sportiva=1.1, custom=.9).get(nome, .25) * (lambda z: z / z.std())(fil(np.tile(y, 3), 'band', [350, 3000])[len(y):2 * len(y)]); ciclo(c, y, -17); MOT[nome].append([c, round(fv, 2)])

def voci():
    F = json.load(open(G + 'strumenti/suoni/frasi.json'))
    for g, l in F.items():
        VOC[g] = []
        for k in range(len(l)):
            x = leggi(f'{D}voci/fatte/{g}_{k}.wav', SR).astype(float); e = np.convolve(abs(x), np.ones(480) / 480, 'same'); w = np.where(e > e.max() * .02)[0]; x = x[max(0, w[0] - 600):w[-1] + 1800]; VOC[g].append(forza(bordi(fil(x, 'high', 90), .004, .04), -18))

def scrivi_file(nome, pezzi, kbps, cicli=False):
    """pezzi: [(chiave, segnale)] -> un mp3 solo; torna {chiave:[inizio, durata]}"""
    o = [np.zeros(int(.1 * SR)), np.array([.9, -.9, .7, -.5, .3]), np.zeros(int(.3 * SR) - int(.1 * SR) - 5)]; t = sum(map(len, o)); d = {}; m = int(.12 * SR)
    for k, x in pezzi:
        if cicli: x2 = np.concatenate([x[-m:], x, x[:m]]); d[k] = [round((t + m) / SR, 4), round(len(x) / SR, 4)]
        else: x2 = x; d[k] = [round(t / SR, 4), round(len(x) / SR, 4)]
        v = np.zeros(int(.07 * SR)); o += [x2, v]; t += len(x2) + len(v)
    y = np.clip(np.concatenate(o), -.98, .98); wavfile.write('/tmp/s.wav', SR, (y * 32767).astype(np.int16)); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/s.wav', '-ac', '1', '-ar', '32000', '-c:a', 'libmp3lame', '-b:a', f'{kbps}k', O + nome], check=True); print(nome, f'{t / SR:.0f}s', os.path.getsize(O + nome) // 1000, 'KB'); return d

if __name__ == '__main__':
    os.makedirs(O, exist_ok=True); effetti(); ce = dict(CIC); CIC.clear(); ambienti(); ca = dict(CIC); CIC.clear(); motori(); cm = dict(CIC); voci(); S, C = {}, {}
    def serie(file, gr, kbps):
        d = scrivi_file(file, [(f'{k}#{i}', x) for k, l in gr.items() for i, x in enumerate(l)], kbps)
        for k, v in d.items(): S.setdefault(k.split('#')[0], []).append([file, *v])
    def giri(file, gr, kbps):
        for k, v in scrivi_file(file, list(gr.items()), kbps, True).items(): C[k] = [file, *v]
    serie('effetti.mp3', EFF, 80); giri('giri.mp3', {**ce, **cm}, 64); giri('ambiente.mp3', ca, 64); serie('voci.mp3', VOC, 64)
    for n in ('pizzica', 'ottanta', 'lofi', 'rock', 'mixo', 'masseria'):
        sr, x = wavfile.read(f'{D}musica/{n}.wav'); giri(n + '.mp3', {'mus_' + n: x / 32768.}, 64 if n in ('mixo', 'masseria') else 80)
    radio = [dict(id='pizzica', nome='Radio Gravina', genere='pizzica e taranta', musica='mus_pizzica', voce='radio_pizzica'), dict(id='ottanta', nome='Onda Ottanta', genere='italo pop anni 80', musica='mus_ottanta', voce='radio_ottanta'), dict(id='lofi', nome='Notte Lenta', genere='lo-fi della sera', musica='mus_lofi', voce='radio_lofi'), dict(id='rock', nome='Statale Rock', genere='rock da strada', musica='mus_rock', voce='radio_rock')]
    F = json.load(open(G + 'strumenti/suoni/frasi.json')); json.dump(dict(suoni=S, cicli=C, motori=MOT, radio=radio, testi={k: [r[1] for r in v] for k, v in F.items()}), open(O + 'indice.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    LIC = lambda u: 'CC0 1.0' if 'publicdomain' in u else 'CC-BY ' + (re.search(r'/by/([\d.]+)', u)[1])
    cr = [dict(nome=I[i]['t'], autore=I[i]['u'], licenza=LIC(I[i]['lic']), url=f'https://freesound.org/s/{i}/', modifiche='tagliato, filtrato, volume pareggiato' + (', colore del suono usato per rifare il motore ai vari regimi' if 'motori' in w else ''), file='suoni/' + ('ambiente.mp3' if 'ambiente' in w else 'giri.mp3' if 'motori' in w else 'effetti.mp3')) for i, w in usati.items()]
    cr += [dict(nome='Musiche delle quattro radio, del bar e della masseria; sirena, vento, rotolamento', autore='composte e sintetizzate da noi (strumenti/suoni/musica.py, costruisci.py)', licenza='nostro', url='', modifiche='', file='suoni/*.mp3')]
    cr += [dict(nome='Voci: Kokoro 82M (im_nicola, if_sara)', autore='hexgrad', licenza='Apache 2.0', url='https://huggingface.co/hexgrad/Kokoro-82M', modifiche='battute scritte da noi, altezza variata', file='suoni/voci.mp3'), dict(nome='Voce sintetica: Piper, paola', autore='OHF-Voice', licenza='CC0', url='https://huggingface.co/rhasspy/piper-voices', modifiche='battute scritte da noi', file='suoni/voci.mp3'), dict(nome='Voce sintetica: Piper, serena (dati: serena-synthetic-it-27h)', autore='committa', licenza='CC-BY 4.0', url='https://huggingface.co/datasets/committa/serena-synthetic-it-27h', modifiche='battute scritte da noi', file='suoni/voci.mp3')]
    json.dump(cr, open(G + 'crediti/suoni.json', 'w'), ensure_ascii=False, indent=0); print(len(cr), 'crediti', sum(os.path.getsize(f) for f in glob.glob(O + '*')) // 1000, 'KB in tutto')
