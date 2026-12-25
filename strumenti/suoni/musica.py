# Musiche originali delle radio e dei locali, scritte e sintetizzate qui dentro (nessun campione altrui). musica.py [nome...] -> /opt/lavoro/suoni/musica/<nome>.wav
# Tutto e' scritto "in tondo": le code dell'ultima battuta rientrano nella prima, cosi il giro non si sente.
import sys, re, numpy as np
from functools import lru_cache
from scipy.signal import lfilter, butter, sosfilt, fftconvolve
from scipy.io import wavfile
SR = 32000; R = np.random.default_rng(7); U = '/opt/lavoro/suoni/musica/'
SEMI = dict(c=0, d=2, e=4, f=5, g=7, a=9, b=11)
def nota(s): m = re.match(r'([a-g])([#b]?)(-?\d)', s); return 440 * 2 ** ((SEMI[m[1]] + {'#': 1, 'b': -1, '': 0}[m[2]] + 12 * int(m[3]) - 57) / 12)
def fil(x, tipo, f, o=2): return sosfilt(butter(o, f, tipo, fs=SR, output='sos'), x)
def adsr(n, a=.005, d=.1, s=.7, r=.05):
    a, d, r = int(a * SR) + 1, int(d * SR) + 1, int(r * SR) + 1; t = np.arange(n + r); e = np.minimum(t / a, 1) * (s + (1 - s) * np.exp(-np.maximum(t - a, 0) / d)); e[n:] *= np.linspace(1, 0, r) ** 1.5; return e
def sega(f, n, det=0., voci=1, vib=0, fase=0.):
    o = np.zeros(n); t = np.arange(n) / SR
    for k in range(voci):
        ff = f * 2 ** (det * (k - (voci - 1) / 2) / 1200); dev = 1 + vib * np.sin(2 * np.pi * 5.4 * t + k) * np.minimum(1, t / .3); p = np.cumsum(ff * dev) / SR + R.random(); q = p % 1; dt = ff / SR; y = 2 * q - 1
        y -= np.where(q < dt, 2 * q / dt - (q / dt) ** 2 - 1, 0) + np.where(q > 1 - dt, ((q - 1) / dt) ** 2 + 2 * (q - 1) / dt + 1, 0); o += y
    return o / voci
@lru_cache(4000)
def corda(f, dur, chiaro=.5, dec=2.5, pizz=.13):
    """corda pizzicata (Karplus-Strong)"""
    n = int(dur * SR); P = SR / f; s = .5 * (1 - chiaro); N = int(P - 1); fr = P - 1 - N; g = 10 ** (-3 / (dec * f)); a = np.zeros(N + 4); a[0] = 1
    c = np.convolve([s / 2, 1 - s, s / 2], [1 - fr, fr]); a[N:N + 4] -= g * c; r = np.random.default_rng(int(f * 10)); x = np.zeros(n); b = int(P) + 1; e = r.uniform(-1, 1, b); e = fil(e, 'low', min(12000, 1500 + 9000 * chiaro), 1); x[:b] = e - e.mean(); k = max(1, int(P * pizz)); x[k:] -= .9 * x[:-k].copy()
    y = lfilter([1], a, x); y[-400:] *= np.linspace(1, 0, 400); return y / (abs(y).max() + 1e-9)
def rumore(n): return R.uniform(-1, 1, n)
def cassa(f0=48, f1=150, d=.16, clic=.3): n = int(.4 * SR); t = np.arange(n) / SR; return np.sin(2 * np.pi * np.cumsum(f0 + (f1 - f0) * np.exp(-t / .025)) / SR) * np.exp(-t / d) + clic * fil(rumore(n), 'high', 1500) * np.exp(-t / .004)
def rullante(tono=190, d=.12, corpo=.5, alto=1500): n = int(.45 * SR); t = np.arange(n) / SR; return corpo * np.sin(2 * np.pi * tono * t * (1 + .3 * np.exp(-t / .01))) * np.exp(-t / .06) + .7 * fil(rumore(n), 'high', alto) * np.exp(-t / d)
def piatto(d=.03, f=6500): n = int(min(1.6, d * 7) * SR); t = np.arange(n) / SR; m = sum(np.sign(np.sin(2 * np.pi * q * t)) for q in (2050, 3071, 4213, 5437, 6311, 7919)) / 6; return fil(.5 * m + .8 * rumore(n), 'high', f, 3) * np.exp(-t / d)
class Pezzo:
    def __init__(s, bpm, battute, quarti=4, swing=0): s.b = 60 / bpm; s.L = int(round(battute * quarti * s.b * SR)); s.q = quarti; s.bus = {}; s.swing = swing
    def metti(s, bus, t, x, v=1.):
        """t in quarti dall'inizio"""
        if s.swing: u = t * 2 % 2; t += s.swing * (1 if .9 < u < 1.6 else 0)
        B = s.bus.setdefault(bus, np.zeros(s.L)); i = int(t * s.b * SR) % s.L; x = x[:s.L]; k = min(len(x), s.L - i); B[i:i + k] += x[:k] * v; B[:len(x) - k] += x[k:] * v
    def tondo(s, bus, f):
        """effetto applicato con riscaldamento: resta in tondo"""
        x = s.bus[bus]; w = min(s.L, SR * 3); s.bus[bus] = f(np.concatenate([x[-w:], x]))[w:w + s.L]
    def eco(s, bus, quarti, g, n=4): x = s.bus[bus]; o = x.copy(); [o.__iadd__(np.roll(x, int(k * quarti * s.b * SR)) * g ** k) for k in range(1, n)]; s.bus[bus] = o
    def riverbero(s, bus, sec, g, alto=5000, pre=.012):
        n = int(sec * 2.5 * SR); t = np.arange(n) / SR; ir = fil(np.random.default_rng(3).normal(0, 1, n), 'low', alto, 1) * np.exp(-t / sec * 2.3); ir = fil(ir, 'high', 250, 1); ir /= np.sqrt((ir ** 2).sum()); x = s.bus[bus]
        s.bus[bus] = x + g * np.roll(np.fft.irfft(np.fft.rfft(x) * np.fft.rfft(np.pad(ir, (0, max(0, s.L - n)))[:s.L]), s.L), int(pre * SR))
    def mix(s, vol, nome, spinta=1.3):
        o = 0
        for k, v in vol.items(): x = s.bus[k]; o = o + x / (np.sqrt((x ** 2).mean()) * 1. + 1e-9) * 10 ** (v / 20)
        w = SR; o = np.concatenate([o[-w:], o]); o = fil(o, 'high', 38); o = o[w:]; env = np.sqrt(np.convolve(np.concatenate([o[-1600:], o, o[:1600]]) ** 2, np.ones(3201) / 3201, 'same'))[1600:-1600]; g = np.minimum(1, (env.mean() * 1.25 / (env + 1e-9)) ** .45); o = o * g; o = np.tanh(o / np.sqrt((o ** 2).mean()) * .2 * spinta) ; o = o / abs(o).max() * .89
        wavfile.write(U + nome + '.wav', SR, (o * 32767).astype(np.int16)); print(nome, f'{s.L / SR:.2f}s rms {20 * np.log10(o.std()):.1f}')
def scrivi(p, bus, t0, testo, unita, suona, v=1.):
    """'e5 d5:2 .:3' -> note di tante unita; . pausa"""
    t = t0
    for w in testo.split():
        if w == '|': continue
        a, _, d = w.partition(':'); d = float(d or 1)
        if a != '.': p.metti(bus, t, suona(nota(a), d * unita * p.b), v * R.uniform(.88, 1.04))
        t += d * unita
    return t
ACC = {'': (0, 4, 7), 'm': (0, 3, 7), '7': (0, 4, 7, 10), 'm7': (0, 3, 7, 10), 'maj7': (0, 4, 7, 11), 'm9': (0, 3, 7, 10, 14), 'maj9': (0, 4, 7, 11, 14), '9': (0, 4, 10, 14), '5': (0, 7, 12), 'm6': (0, 3, 7, 9)}
def acc(s, ott=3):
    m = re.match(r'([a-g][#b]?)(.*)', s); f = nota(m[1] + str(ott)); return [f * 2 ** (k / 12) for k in ACC[m[2]]]
def chit(f, d): return corda(round(f, 2), round(min(d + .35, 2.5), 2), .55, 1.6)

def pizzica():
    p = Pezzo(126, 32); u = 1 / 3
    def org(f, d):
        n = int(d * SR * .93); x = sega(f, n, 14, 3) * .6 + sega(f * 2, n, 10, 2) * .3; e = adsr(n, .018, .3, .8, .04); return np.pad(x, (0, len(e) - n), 'edge') * e
    def viol(f, d): n = int(d * SR * .97); x = sega(f, n, 6, 2, .006); e = adsr(n, .045, .3, .85, .06); return np.pad(x, (0, len(e) - n), 'edge') * e
    A = ['e5 e5 d5 c5 d5 c5 b4 c5 b4 a4:2 a4', 'c5 c5 b4 a4 b4 c5 b4 a4 g#4 a4:3', 'e5 e5 d5 c5 d5 e5 f5 e5 d5 c5:2 c5', 'b4 c5 d5 c5 b4 a4 g#4 a4 b4 a4:3']
    B = ['a5:2 a5 g5 a5 g5 f5 g5 f5 e5:2 e5', 'f5:2 f5 e5 f5 e5 d5 e5 d5 c5:2 c5', 'd5:2 d5 c5 d5 e5 f5 e5 d5 c5 b4 a4', 'b4 b4 c5 d5 c5 b4 a4:3 a4 e5 a4']
    C = ['a4:3 c5:3 e5:4 d5 c5', 'd5:3 c5:3 b4:4 c5 d5', 'e5:3 f5:3 g5:4 f5 e5', 'f5 e5 d5 c5 b4 g#4 a4:6']
    gA, gB, gC = ['am', 'am', 'am', 'e7'], ['am', 'dm', 'dm', 'e7'], ['am', 'g', 'c', 'e7']
    forma = [('t', A, gA), ('o', A, gA), ('ov', B, gB), ('o', A, gA), ('v', C, gC), ('vo', C, gC), ('ov', B, gB), ('ov', A, gA)]
    for s, (chi, M, G) in enumerate(forma):
        for b in range(4):
            t = (s * 4 + b) * 4; a = acc(G[b] if not (b == 3) else G[b], 3)
            if 'o' in chi: scrivi(p, 'org', t, M[b], u, org)
            if 'v' in chi: scrivi(p, 'viol', t, M[b], u, lambda f, d: viol(f, d), 1 if chi[0] == 'v' else .6)
            for q in range(4):
                h = a if not (b == 3 and q >= 2 and s != 0) else acc('am', 3)
                for k, (o, v) in enumerate(((0, 1), (1, .35), (2, .7))):
                    for j, f in enumerate(h[::-1] if k == 1 else h): p.metti('chit', t + q + o * u + j * .008, chit(f * (1 if j else 1), .22), v * R.uniform(.75, 1))
                if s: p.metti('basso', t + q, corda(round(h[0] / 2 if q % 2 == 0 else h[2] / 4 * (1 if h[2] / 4 > 60 else 2), 2), .5, .25, .8), 1)
    n = int(.5 * SR); tt = np.arange(n) / SR; pelle = np.sin(2 * np.pi * np.cumsum(82 + 60 * np.exp(-tt / .02)) / SR) * np.exp(-tt / .11) + .25 * fil(rumore(n), 'band', [300, 1800]) * np.exp(-tt / .02); sch = fil(rumore(n), 'band', [500, 3500]) * np.exp(-tt / .018) + .5 * np.sin(2 * np.pi * 240 * tt) * np.exp(-tt / .04)
    def son(): return sum(np.sin(2 * np.pi * q * R.uniform(.99, 1.01) * tt + R.random() * 6) for q in (5200, 6150, 7340, 8420, 9870)) / 5 * np.exp(-tt / .035) + .5 * fil(rumore(n), 'high', 6000) * np.exp(-tt / .02)
    for q in range(128):
        for k, v in ((0, 1), (1, .5), (2, .72)):
            j = R.uniform(-.006, .006); p.metti('sonagli', q + k * u + j, son(), v * R.uniform(.7, 1))
            if k == 0: p.metti('tamb', q + j, pelle, 1 if q % 2 == 0 else .7)
            if k == 2: p.metti('tamb', q + 2 * u + j, sch, .55 if q % 2 else .4)
            if k == 1 and q % 4 == 3: p.metti('tamb', q + u + j, sch, .5)
        if q >= 32 and q % 2: n2 = int(.12 * SR); p.metti('mani', q, fil(rumore(n2), 'band', [900, 2800]) * np.exp(-np.arange(n2) / SR / .025), 1)
    p.tondo('org', lambda x: fil(fil(x, 'low', 4200), 'high', 220)); p.tondo('viol', lambda x: fil(x, 'low', 3800) + .5 * fil(x, 'band', [900, 1500])); p.riverbero('viol', .9, .5); p.riverbero('org', .6, .3); p.riverbero('mani', .4, .5); p.riverbero('tamb', .4, .2)
    p.mix(dict(org=-5, viol=-7, chit=-8, basso=-6, tamb=-3, sonagli=-19, mani=-19), 'pizzica')

def ottanta():
    p = Pezzo(118, 32)
    strofa, rit, ponte = ['am', 'f', 'c', 'g'], ['f', 'g', 'em', 'am'], ['dm', 'em', 'f', 'g']
    forma = [(strofa, 0), (strofa, 1), (rit, 2), (rit, 3), (strofa, 1), (ponte, 4), (rit, 2), (rit, 3)]
    mel = {1: 'e4:1.5 g4:.5 a4:1 c5:1 | a4:1.5 g4:.5 f4:2 | e4:1.5 g4:.5 c5:1 e5:1 | d5:2.5 c5:.5 b4:1', 2: 'a4:.5 a4:.5 c5:1 a4:.5 c5:.5 f5:1 | e5:1.5 d5:.5 b4:2 | g4:.5 g4:.5 b4:1 g4:.5 b4:.5 e5:1 | d5:.5 c5:1.5 a4:2',
           3: 'a4:.5 c5:.5 f5:1 e5:.5 f5:.5 g5:1 | g5:1.5 f5:.5 d5:2 | e5:.5 d5:.5 b4:1 e5:.5 d5:.5 g4:1 | c5:1 b4:.5 c5:.5 a4:2', 4: 'f5:2 e5:1 d5:1 | e5:2 d5:1 b4:1 | c5:2 a4:1 c5:1 | d5:3 e5:1'}
    def lead(f, d): n = int(d * SR * .95); x = sega(f, n, 12, 3, .004) + .5 * np.sign(sega(f / 2 * 1.002, n)); x = fil(x, 'low', min(6000, f * 7)); e = adsr(n, .012, .25, .65, .09); return np.pad(x, (0, len(e) - n), 'edge') * e
    def pad(f, d): n = int(d * SR); x = sega(f, n, 22, 5); e = adsr(n, .12, .5, .9, .35); return np.pad(x, (0, len(e) - n), 'reflect') * e
    def bas(f, d): n = int(d * SR * .8); x = sega(f, n) + .6 * np.sign(sega(f, n)); t = np.arange(n) / SR; y = fil(x, 'low', 380) + fil(x, 'low', 1700) * np.exp(-t / .05); return y * adsr(n, .003, .1, .6, 0)[:n]
    def pl(f, d): n = int(.25 * SR); t = np.arange(n) / SR; return fil(sega(f, n, 8, 2), 'low', 3200) * np.exp(-t / .07)
    for s, (G, m) in enumerate(forma):
        for b in range(4):
            t = (s * 4 + b) * 4; a = acc(G[b], 3)
            for f in a: p.metti('pad', t, pad(f * (2 if f < 160 else 1), 4 * p.b))
            for k in range(8): f = a[0] / 2 if a[0] < 180 else a[0] / 4; p.metti('basso', t + k / 2, bas(f * (2 if k % 2 else 1), .5 * p.b), 1 if k % 2 == 0 else .75)
            arp = [a[0], a[1], a[2], a[0] * 2, a[2], a[1] * 2, a[2], a[1]]
            for k in range(16): p.metti('arp', t + k / 4, pl(arp[k % 8] * 2, .2), .9 if k % 4 == 0 else .55)
            for q in range(4):
                p.metti('cassa', t + q, cassa(50, 170, .13)); p.metti('piatti', t + q + .5, piatto(.055), .9)
                for k in range(4): p.metti('piatti', t + q + k / 4, piatto(.015, 7500), .35)
                if q % 2 and s: p.metti('rull', t + q, rullante(210, .13, .6, 1200))
            if b == 3 and s:
                for k in range(3 if s % 2 else 6): p.metti('tom', t + 4 - (3 if s % 2 else 6) / 4 + k / 4, cassa(150 - 18 * k, 260 - 25 * k, .16, .2))
        if m in mel: scrivi(p, 'lead', s * 16, mel[m], 1, lead)
        if m == 0: scrivi(p, 'camp', s * 16, 'a5:3 e5:1 | c6:3 a5:1 | g5:3 e5:1 | d5:2 g5:2', 1, lambda f, d: (lambda t: np.sin(2 * np.pi * f * t + 2.2 * np.exp(-t / .15) * np.sin(2 * np.pi * 3.5 * f * t)) * np.exp(-t / .5))(np.arange(int(1.8 * SR)) / SR))
    # la cassa "respira": tastiere piu basse sul colpo
    t = np.arange(p.L) / SR / p.b % 1; p.bus['pad'] *= .55 + .45 * np.minimum(1, t / .6)
    p.tondo('pad', lambda x: fil(fil(x, 'low', 2600), 'high', 220)); p.eco('lead', .75, .32); p.eco('arp', .75, .4); p.riverbero('lead', 1.2, .35); p.riverbero('camp', 1.5, .5); p.riverbero('tom', .8, .4)
    p.riverbero('rull', .7, .7)
    p.mix(dict(pad=-11, basso=-4.5, arp=-15, cassa=-3, piatti=-20, rull=-8, tom=-14, lead=-6, camp=-15), 'ottanta', 1.4)

def rhodes(f, d, v=1.):
    n = int((d + .4) * SR); t = np.arange(n) / SR; x = np.sin(2 * np.pi * f * t + (1.1 * np.exp(-t / .35) + .25) * np.sin(2 * np.pi * f * t)) + .16 * np.exp(-t / .08) * np.sin(2 * np.pi * f * 7 * t); e = np.exp(-t / (1.6 * (220 / f) ** .3)); e[:80] *= np.linspace(0, 1, 80); k = int(.3 * SR); e[-k:] *= np.linspace(1, 0, k); return x * e * (1 + .12 * np.sin(2 * np.pi * 4.6 * t))
def lofi():
    p = Pezzo(76, 20, swing=.07); G = ['dm9', 'g9', 'cmaj9', 'am9', 'fmaj9', 'em7', 'dm9', 'g9']; G = G + G + ['fmaj9', 'em7', 'am9', 'am9']
    mel = {4: 'e5:1 g5:.5 e5:.5 d5:1 c5:1 | b4:1.5 g4:.5 b4:2 | . a4:.5 c5:.5 e5:1 d5:1 | b4:3 .:1', 8: '.:1 a4:.5 c5:.5 f5:1 e5:1 | d5:1.5 b4:.5 a4:2 | .:1 e5:.5 g5:.5 b5:1 g5:1 | e5:2.5 .:1.5', 12: 'c5:1 e5:1 g5:.5 e5:.5 c5:1 | d5:2 b4:1 g4:1 | f4:.5 a4:.5 c5:1 e5:2 | d5:1 b4:3'}
    for b, g in enumerate(G):
        a = acc(g, 3); t = b * 4; a = [f / 2 if f > 330 else f for f in a]
        for j, f in enumerate(a[1:] if len(a) > 3 else a): p.metti('ep', t + j * .03, rhodes(f, 1.6 * p.b), .9); p.metti('ep', t + 2.5 + j * .02, rhodes(f, 1.2 * p.b), .6)
        r = a[0] / 2 if a[0] > 130 else a[0]; r = r / 2 if r > 98 else r
        for q, f, d in ((0, r, 1.2), (1.5, r, .4), (2.5, r * 1.5, .7), (3.5, r * 2 ** (10 / 12) if 'm' in g and 'maj' not in g else r * 2, .4)):
            n = int(d * p.b * SR); tt = np.arange(n) / SR; p.metti('basso', t + q, (np.sin(2 * np.pi * f * tt) + .25 * np.sin(4 * np.pi * f * tt)) * adsr(n, .01, .4, .6, 0)[:n] * np.minimum(1, (n - np.arange(n)) / 600))
        if b >= 2 and b not in (16, 17):
            for q in (0, 1.75, 2.5): p.metti('batt', t + q, cassa(46, 120, .14, .15), 1 if q != 1.75 else .6)
            for q in (1, 3): p.metti('batt', t + q + .02, rullante(180, .1, .5, 900), .7)
            for k in range(8): p.metti('piatti', t + k / 2, piatto(.022, 6000), R.uniform(.4, .9))
    for b, m in mel.items(): scrivi(p, 'mel', b * 4, m, 1, lambda f, d: corda(round(f, 2), 1.5, .3, 1.8, .3))
    x = np.zeros(p.L); i = R.integers(0, p.L, 420); x[i] = R.normal(0, 1, 420); p.bus['fruscio'] = fil(x, 'band', [900, 5000]) * 3 + .012 * fil(rumore(p.L), 'low', 4000)
    p.tondo('batt', lambda x: fil(np.tanh(x * 1.5), 'low', 5000)); p.tondo('ep', lambda x: fil(x, 'low', 2600)); p.eco('mel', .75, .35); p.riverbero('mel', 1.4, .5); p.riverbero('ep', 1.1, .25)
    p.mix(dict(ep=-7, basso=-6, batt=-5, piatti=-23, mel=-10, fruscio=-31), 'lofi', 1.1)

def rock():
    p = Pezzo(112, 28); vs, rt, br = ['a5', 'a5', 'g5', 'd5'], ['d5', 'a5', 'e5', 'g5'], ['f#5', 'd5', 'e5', 'e5']; forma = [(vs, 'v'), (vs, 'v'), (rt, 'r'), (rt, 'r'), (vs, 's'), (rt, 's'), (br, 'b')]
    solo = {'0': 'a4:.5 c5:.5 d5:1 e5:1.5 d5:.5 | c5:.5 d5:.5 c5:.5 a4:.5 g4:.5 a4:1.5 | d5:.5 e5:.5 g5:1 e5:.5 d5:.5 b4:1 | d5:1 f#5:1 a5:2', '1': 'a5:1.5 f#5:.5 d5:1 f#5:1 | e5:1 c#5:.5 a4:.5 e5:2 | g5:.5 e5:.5 b4:.5 e5:.5 g5:1 b5:1 | a5:.5 g5:.5 d5:1 b4:1 g4:1'}
    def ch(f, d, muto=False): return corda(round(f, 2), round(min(d + .05, 3), 2), .55 if not muto else .12, 3.5 if not muto else .25, .2)
    def sl(f, d): n = int(d * SR); x = sega(f, n, 3, 2, .009); e = adsr(n, .008, .4, .8, .05); return np.pad(x, (0, len(e) - n), 'edge') * e
    ns = 0
    for s, (G, k) in enumerate(forma):
        for b in range(4):
            t = (s * 4 + b) * 4; a = [f / 2 if f > 175 else f for f in acc(G[b], 3)[:1]]; f = a[0] / 2 if a[0] > 150 else a[0]; f = f if f > 78 else f * 2; tri = (f, f * 1.4983, f * 2)
            rit = [(0, 1.4, 0), (1.5, .4, 1), (2, .4, 1), (2.5, .9, 0), (3.5, .45, 1)] if k in 'vs' else [(0, 1.9, 0), (2, .9, 0), (3, .45, 0), (3.5, .45, 0)] if k == 'r' else [(q / 2, .4, 1) for q in range(8)]
            for q, d, m in rit:
                for j, g in enumerate(tri):
                    for l in ('g1', 'g2'): p.metti(l, t + q + j * .006, ch(g * (1.0015 if l == 'g2' else 1), d * p.b, bool(m)), 1 if not m else .7)
            for q in range(8): p.metti('basso', t + q / 2, corda(round(f / 2 if f > 82 else f / 2, 2), .34, .35, 1.2, .18), 1 if q % 2 == 0 else .8)
            for q in range(4):
                if k != 'b': p.metti('cassa', t + q, cassa(55, 180, .12, .5), 1 if q % 2 == 0 else 0) ; (p.metti('cassa', t + 2.5, cassa(55, 180, .12, .5), .9) if q == 2 else None)
                else: p.metti('cassa', t + q, cassa(55, 180, .12, .5), .8)
                if q % 2 and k != 'b': p.metti('rull', t + q, rullante(200, .14, .8, 1100))
                for h in (0, .5): p.metti('piatti', t + q + h, piatto(.028 if k != 'r' else .12, 6000 if k != 'r' else 4500), .8 if h == 0 else .5)
            if b == 0: p.metti('crash', t, piatto(.45, 4000))
            if b == 3 and s % 2 or k == 'b' and b == 3:
                for h in range(8): p.metti('rull', t + 2 + h / 4, rullante(200 - 8 * h, .1, .8), .4 + .07 * h)
        if k == 's': scrivi(p, 'solo', s * 16, solo[str(ns)], 1, sl); ns += 1
    def ampli(x, g, lo=4200): x = fil(x, 'high', 110); x = np.tanh(x * g + .15) - .15; x = fil(fil(x, 'low', lo, 4), 'high', 90); return x + .8 * fil(x, 'band', [1500, 2900])
    for g in ('g1', 'g2'): p.bus[g] /= np.abs(p.bus[g]).max(); p.tondo(g, lambda x: ampli(x, 14 if g == 'g1' else 9, 4200 if g == 'g1' else 3600))
    p.bus['solo'] /= abs(p.bus['solo']).max(); p.tondo('solo', lambda x: ampli(fil(x, 'low', 3500), 5, 3800)); p.eco('solo', .75, .28); p.riverbero('solo', 1.1, .3); p.riverbero('rull', .6, .45); p.riverbero('g1', .5, .15)
    p.mix(dict(g1=-8, g2=-9.5, basso=-6, cassa=-5, rull=-8, piatti=-23, crash=-21, solo=-7.5), 'rock', 1.4)

def mixo():
    # sottofondo da bar: bossa leggera, piano elettrico e chitarra
    p = Pezzo(104, 16); G = ['cmaj9', 'cmaj9', 'dm9', 'g9', 'em7', 'am9', 'dm9', 'g9'] * 2
    for b, g in enumerate(G):
        t = b * 4; a = acc(g, 3); r = a[0] / 2 if a[0] > 175 else a[0]
        for q in (0, 1.5, 2.5, 3.5 if b % 2 else 3):
            for j, f in enumerate(a[1:]): p.metti('chit', t + q + j * .01, corda(round(f, 2), .7, .3, 1.1, .25), .8)
        for q, f in ((0, r), (1.5, r * 1.5), (2, r * 1.5), (3.5, r)): p.metti('basso', t + q, corda(round(f / (2 if f > 110 else 1), 2), .8, .12, 1., .3))
        for q in (0, .75, 1.5, 2.5, 3.25): p.metti('perc', t + q, piatto(.012, 5000) * .4, 1); 
        for k in range(8): p.metti('perc', t + k / 2, fil(rumore(2400), 'high', 5000) * np.hanning(2400), .22 if k % 2 else .35)
    scrivi(p, 'ep', 0, 'e5:1.5 d5:.5 b4:2 | g4:1 b4:.5 d5:.5 e5:2 | f5:1.5 e5:.5 c5:1 a4:1 | b4:3 .:1 | g5:1.5 e5:.5 d5:1 b4:1 | c5:2 e5:1 c5:1 | a4:1 c5:1 f5:1 e5:1 | d5:4', 1, lambda f, d: rhodes(f, d), 1)
    scrivi(p, 'ep', 36, 'e5:.5 g5:1.5 .:2 | a5:1 f5:.5 e5:.5 c5:2 | b4:1 d5:1 f5:2 | e5:1.5 d5:.5 b4:2 | c5:1 b4:.5 c5:.5 e5:2 | d5:1 c5:.5 a4:.5 c5:2 | b4:2 d5:2', 1, lambda f, d: rhodes(f, d), 1)
    p.riverbero('ep', 1.2, .35); p.riverbero('chit', .8, .25); p.mix(dict(chit=-7, basso=-8, perc=-22, ep=-7), 'mixo', 1.)

def masseria():
    # chitarra e mandolino in tre quarti, da sera in cortile
    p = Pezzo(96, 20, 3); G = ['c', 'c', 'g', 'g', 'dm', 'g', 'c', 'c', 'am', 'am', 'em', 'em', 'f', 'c', 'g', 'c', 'f', 'c', 'g', 'c']
    for b, g in enumerate(G):
        a = acc(g, 3); t = b * 3; p.metti('chit', t, corda(round(a[0] / (2 if a[0] > 150 else 1), 2), 1.8, .35, 2.2), 1.1)
        for q in (1, 2):
            for j, f in enumerate(a): p.metti('chit', t + q + j * .018, corda(round(f * (2 if f < 160 else 1), 2), 1., .45, 1.4), .5)
        for k in (.5, 1.5, 2.5): p.metti('chit', t + k, corda(round(a[int(k) % 3] * 2, 2), .8, .4, 1.4), .3)
    def mand(f, d):
        n = int((d + .2) * SR); o = np.zeros(n)
        if d < .8: x = corda(round(f, 2), round(d + .2, 2), .75, 1.3); o[:len(x)] = x[:n]; return o
        k = 0; pas = .072
        while k * pas < d:
            x = corda(round(f * (1.001 if k % 2 else 1), 2), .3, .7, .9); i = int((k * pas + R.uniform(0, .006)) * SR); q = min(len(x), n - i); o[i:i + q] += x[:q] * (.75 if k % 2 else .95) * (1 if k else 1.2); k += 1
        return o * .8
    scrivi(p, 'mand', 0, 'g4:1 c5:1 e5:1 | g5:2 e5:1 | d5:1 b4:1 d5:1 | g5:3 | f5:1 e5:1 d5:1 | b4:2 d5:1 | c5:3 | .:3 | e5:1 a5:1 g5:1 | e5:2 c5:1 | b4:1 e5:1 d5:1 | b4:3 | a4:1 c5:1 f5:1 | e5:2 g5:1 | f5:1 d5:1 b4:1 | c5:3 | a5:1.5 g5:.5 f5:1 | g5:2 e5:1 | d5:1 f5:1 b4:1 | c5:3', 1, mand)
    p.riverbero('mand', 1., .35); p.riverbero('chit', .8, .25); p.mix(dict(chit=-6, mand=-7), 'masseria', .95)
TUTTE = dict(pizzica=pizzica, ottanta=ottanta, lofi=lofi, rock=rock, mixo=mixo, masseria=masseria)
if __name__ == '__main__':
    for n in sys.argv[1:] or TUTTE: TUTTE[n]()
