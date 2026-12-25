# Misura i 478 punti del viso di una foto o di una resa: python misura.py immagine uscita.json [anteprima.jpg]
import sys, json, numpy as np
from PIL import Image, ImageDraw
import mediapipe as mp
im = Image.open(sys.argv[1]).convert('RGB'); a = np.asarray(im)
with mp.solutions.face_mesh.FaceMesh(static_image_mode=True, max_num_faces=1, refine_landmarks=True, min_detection_confidence=.3) as f: r = f.process(a)
if not r.multi_face_landmarks: print('NESSUN VISO'); sys.exit(1)
L = np.array([(p.x * im.width, p.y * im.height, p.z * im.width) for p in r.multi_face_landmarks[0].landmark]); json.dump({'w': im.width, 'h': im.height, 'p': L.round(3).tolist()}, open(sys.argv[2], 'w')); print(len(L), 'punti', L.min(0).round(), L.max(0).round())
if len(sys.argv) > 3:
    d = ImageDraw.Draw(im); q = max(1, im.width // 500)
    for x, y, _ in L: d.ellipse((x - q, y - q, x + q, y + q), fill=(0, 255, 90))
    im.thumbnail((900, 900)); im.save(sys.argv[3], quality=90)
