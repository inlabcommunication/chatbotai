# Scarica i movimenti grezzi (solo dati) in /opt/lavoro/animazioni: python3 -I animazioni_scarica.py
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
D = '/opt/lavoro/animazioni/'; H = 'https://huggingface.co/datasets/codepawl/'
RB = '''m-idle-neutral-01 m-idle-neutral-02 m-idle-neutral-09 m-idle-waiting-02 f-idle-neutral-01 f-idle-neutral-03 f-idle-waiting-01 m-idle-nervous-03 f-idle-nervous-03 m-idle-stretch-arms-01
m-cheer-04 m-cheer-05 m-claphands-01 m-gestic-laugh-loud m-gestic-laugh-low m-gestic-talk-neutral-01 m-gestic-talk-relaxed-01 f-gestic-talk-neutral-01 m-gestic-talk-excited-01 m-gestic-listen-neutral-02 m-gestic-listen-accept-05 m-gestic-talk-cool m-gestic-listen-nervous-01
m-cell-phone-talk-01 m-cell-phone-textmessage m-take-picture m-wave-01 m-wave-02 m-dancing-neutral m-dancing-cool f-dancing-neutral m-drink-drinking m-drink-idle m-sit-chair-idle-neutral-01 m-sit-chair-breathe-01 m-sit-chair-idle-relaxed-01
m-sit-table-idle-neutral-01 m-sit-table-breathe-01 m-sit-table-gestic-thoughtful m-work-mid m-work-table f-work-mid f-work-table m-idle-touch-face-01 m-idle-touch-face-02 m-idle-scratch-head-01 m-hold-bag-idle m-try-door-outwards m-try-door-inwards m-crouch-gestic m-crouch-idle m-gestic-presentation-left-01 m-gestic-presentation-right-01 m-documents-note m-idle-look-around-03'''.split()
CMU = '''07_01 137_29 137_24 137_38 137_33 09_01 09_04 16_55 35_22 104_54 105_32 142_16 142_17 79_73 81_05 81_06 82_06 118_01 118_09 16_01 16_03 13_39 118_28
14_01 13_17 143_23 143_24 113_13 111_19 144_20 144_05 74_03 141_14 80_10 17_10 144_07 90_17 90_18 90_16 77_16 77_18 140_08 139_18 114_02 111_12 113_08 111_06
105_06 111_15 144_19 79_76 80_38 143_18 111_09 113_15 114_16 75_17 79_06 141_23 18_01 80_01 79_12 80_24 79_90 02_10 137_27 115_06 143_11 111_36 113_26 81_01 62_07 62_10 80_32 79_10 79_13 80_16 80_31 79_31 111_39 113_29 79_92 79_88 124_07 124_01 111_33 113_24 124_02 69_16 69_18 22_18 139_25 143_32 86_09'''.split()
ST = 'Neutral_FW Neutral_FR Neutral_BW Neutral_SW Neutral_ID Old_FW Old_ID Rushed_FR Rushed_FW Followed_FR WildArms_FR ArmsAboveHead_ID ArmsFolded_ID HandsInPockets_FW LeanBack_ID WiggleHips_FW Strutting_FW Proud_FW Neutral_TR1 Neutral_SR Elated_FR Crouched_ID'.split()
nomi = {}
for l in open('/opt/lavoro/anim/meta.jsonl'):
    d = json.loads(l); nomi[d['id'].split('-')[0]] = d['id']
lavori = [(f'{D}rb/{i}.glb', f'{H}rocketbox-motions-glb/resolve/main/engine/{i}/{i}.glb') for i in RB]
for i in CMU:
    n = nomi.get(i)
    if n: lavori.append((f'{D}cmu/{i}.glb', f'{H}cmu-mocap-glb/resolve/main/engine/{n}/{n}.glb'))
    else: print('manca', i)
st = [json.loads(l) for l in open(D + 'meta_100.jsonl')]; rep = sys.argv[1] if len(sys.argv) > 1 else '100style-mocap-glb'
ids = {x['id'] for x in st}
for i in ST:
    if i in ids: lavori.append((f'{D}st/{i}.glb', f'{H}{rep}/resolve/main/engine/{i}/{i}.glb'))
    else: print('manca', i)
def va(x):
    f, u = x
    if os.path.exists(f) and os.path.getsize(f) > 1e6: return
    r = subprocess.run(['curl', '-sfL', '-m', '100', '--retry', '3', '-o', f, u]).returncode
    if r: return f'{f} errore {r}'
with ThreadPoolExecutor(8) as p: print([r for r in p.map(va, lavori) if r])
