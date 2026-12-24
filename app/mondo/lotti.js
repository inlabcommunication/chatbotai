// Tanti oggetti uguali (finestre, balconi, alberi, lampioni) disegnati insieme: un disegno per materiale.
// Gli oggetti stanno in gruppi di una trentina di metri: si sceglie il livello di dettaglio e cosa si vede per gruppo, non uno per uno.
import * as THREE from 'three';
const CELLA = 30, _m = new THREE.Matrix4(), _f = new THREE.Frustum(), _b = new THREE.Box3(), _s = new THREE.Sphere(), _v = new THREE.Vector3(), BIANCO = new THREE.Color(1, 1, 1);
/** Prende da un pacco i nodi per nome e ne fa geometrie semplici in metri: nome -> [{mat, geo}] */
function sgrana(nodo, attr) {
  const r = []; nodo.updateWorldMatrix(true, true); const inv = new THREE.Matrix4().copy(nodo.matrixWorld).invert();
  nodo.traverse(o => {
    if (!o.isMesh) return; const g = new THREE.BufferGeometry(), m = _m.multiplyMatrices(inv, o.matrixWorld), P = o.geometry.attributes, n = P.position.count;
    for (const k of attr) { const w = k === 'uv' ? 2 : k === 'color' ? 4 : 3, a = new Float32Array(n * w), q = P[k]; for (let i = 0; i < n; i++) for (let c = 0; c < w; c++) a[i * w + c] = q ? (c < q.itemSize ? q.getComponent(i, c) : 1) : k === 'color' ? 1 : 0; g.setAttribute(k, new THREE.BufferAttribute(a, w)); }
    g.attributes.position.applyMatrix4(m); g.attributes.normal.applyNormalMatrix(new THREE.Matrix3().getNormalMatrix(m));
    let ix = o.geometry.index ? Uint32Array.from(o.geometry.index.array) : Uint32Array.from({ length: n }, (_, i) => i); if (m.determinant() < 0) for (let i = 0; i < ix.length; i += 3) { const t = ix[i]; ix[i] = ix[i + 1]; ix[i + 1] = t; }
    g.setIndex(new THREE.BufferAttribute(ix, 1)); r.push({ mat: o.material, geo: g });
  });
  // piu' pezzi con lo stesso materiale (un filare di viti) diventano una geometria sola: un disegno invece di tanti
  const per = new Map(); for (const e of r) per.has(e.mat) ? per.get(e.mat).push(e.geo) : per.set(e.mat, [e.geo]); if (per.size === r.length) return r;
  return [...per].map(([mat, l]) => { if (l.length === 1) return { mat, geo: l[0] }; const g = new THREE.BufferGeometry(), I = new Uint32Array(l.reduce((n, q) => n + q.index.count, 0)); for (const k of attr) { const w = l[0].attributes[k].itemSize, a = new Float32Array(l.reduce((n, q) => n + q.attributes[k].array.length, 0)); let p = 0; for (const q of l) { a.set(q.attributes[k].array, p); p += q.attributes[k].array.length; } g.setAttribute(k, new THREE.BufferAttribute(a, w)); } let p = 0, v = 0; for (const q of l) { for (let i = 0; i < q.index.count; i++) I[p++] = v + q.index.getX(i); v += q.attributes.position.count; q.dispose(); } g.setIndex(new THREE.BufferAttribute(I, 1)); return { mat, geo: g }; });
}
export class Lotti {
  /** scena three, radice del pacco (m.scena), nomi: {nome:[nodoVicino, nodoMedio?, nodoLontano?]}, o: {capienza, distanze:[..], colore:bool, ombre:[bool,bool], materiali:f(mat)->mat} */
  constructor(scena, radice, nomi, o = {}) {
    this.o = { capienza: 4000, distanze: [30, 110, 400], ombre: [true, true, false], ...o }; this.gruppi = new Map(); this.reti = []; this.tipi = {}; this.livelli = this.o.distanze.length; this.vuoti = []; this.quanti = 0; this.scena = scena;
    const attr = ['position', 'normal', 'uv', ...(o.vertici ? ['color'] : [])], per = new Map();
    for (const [nome, liv] of Object.entries(nomi)) {
      const T = this.tipi[nome] = { liv: [] }; const box = new THREE.Box3();
      for (const l of liv) { if (l === null) { T.liv.push([]); continue; } const nodo = typeof l === 'string' ? radice.getObjectByName(l) : l; if (!nodo) { console.warn('nodo mancante', l); T.liv.push(T.liv.at(-1) || []); continue; } const p = nodo.position.clone(); nodo.position.set(0, 0, 0); const L = sgrana(nodo, attr); nodo.position.copy(p); T.liv.push(L.map(({ mat, geo }) => { if (!per.has(mat.uuid)) per.set(mat.uuid, { mat, geo: [], v: 0, i: 0 }); const q = per.get(mat.uuid); q.geo.push(geo); q.v += geo.attributes.position.count; q.i += geo.index.count; geo.computeBoundingBox(); box.union(geo.boundingBox); return { mat: mat.uuid, geo }; })); }
      while (T.liv.length < this.livelli) T.liv.push(T.liv.at(-1)); T.raggio = box.isEmpty() ? 1 : box.getBoundingSphere(_s).radius + _s.center.length();
    }
    for (const [k, q] of per) {
      const mat = this.o.materiali ? this.o.materiali(q.mat) : q.mat.clone(); mat.vertexColors = !!o.vertici && mat.vertexColors;
      const b = new THREE.BatchedMesh(this.o.capienza, q.v, q.i, mat); b.name = 'lotto_' + q.mat.name; b.perObjectFrustumCulled = false; b.sortObjects = false; b.frustumCulled = false; b.castShadow = true; b.receiveShadow = true; b.matrixAutoUpdate = false; const id = new Map(); for (const g of q.geo) id.set(g, b.addGeometry(g)); const g0 = b.addInstance(0); b.setColorAt(0, BIANCO);
      const rete = { b, id, nome: q.mat.name, chiave: k, mat }; b.onBeforeRender = (r, s, cam) => this.#riempi(rete, cam, false); b.onBeforeShadow = (r, ob, cam, sc) => this.#riempi(rete, sc, true); this.reti.push(rete); scena.add(b); for (const g of q.geo) g.dispose();
    }
    // tutti i lotti hanno le stesse istanze: riempiamo le matrici una volta sola e le dividiamo fra i materiali
    const A = this.reti[0].b; this.mat = A._matricesTexture; this.col = A._colorsTexture; for (const r of this.reti) { if (r.b !== A) { r.b._matricesTexture.dispose(); r.b._matricesTexture = this.mat; r.b._colorsTexture?.dispose(); } r.b._colorsTexture = !this.o.tinge || this.o.tinge(r.nome) ? this.col : null; r.b.colorTexture = r.b._colorsTexture; }
    for (const T of Object.values(this.tipi)) T.liv = T.liv.map(l => l.map(({ mat, geo }) => { const r = this.reti.find(r => r.chiave === mat), i = r.b.getGeometryRangeAt(r.id.get(geo)); return { r, start: i.start * r.b.geometry.index.array.BYTES_PER_ELEMENT, count: i.count }; }));
    this.vista = { x: 0, y: 0, z: 0 }; this.ultima = null; this.segno = 0; this.memoria = new Map();
  }
  /** mette un oggetto; matrice THREE.Matrix4; colore THREE.Color; gruppo = nome del pezzo di paese a cui appartiene (per toglierli tutti insieme) */
  metti(nome, matrice, colore = BIANCO, pezzo = '', extra = 1) {
    const T = this.tipi[nome]; if (!T) return -1; if (!this.vuoti.length && this.quanti >= this.o.capienza) { if (!this.pieno) { this.pieno = true; console.warn('lotto pieno', this.reti[0]?.nome); } return -1; }
    const i = this.vuoti.length ? this.vuoti.pop() : this.quanti++, e = matrice.elements; matrice.toArray(this.mat.image.data, i * 16); colore.toArray(this.col.image.data, i * 4); this.col.image.data[i * 4 + 3] = extra; this.mat.needsUpdate = this.col.needsUpdate = true;
    const k = pezzo + '|' + Math.floor(e[12] / CELLA) + ',' + Math.floor(e[14] / CELLA); let g = this.gruppi.get(k); if (!g) this.gruppi.set(k, g = { k, pezzo, box: new THREE.Box3(), voci: [], liste: null, liv: -1 }); const sc = Math.max(Math.hypot(e[0], e[1], e[2]), Math.hypot(e[4], e[5], e[6]), Math.hypot(e[8], e[9], e[10])); _s.center.set(e[12], e[13], e[14]); _s.radius = T.raggio * sc; g.box.union(_s.getBoundingBox(_b)); g.voci.push(i, T); g.liste = null; this.memoria.set(i, g); this.sporco = true; return i;
  }
  tingi(i, colore) { if (i < 0) return; colore.toArray(this.col.image.data, i * 4); this.col.needsUpdate = true; }
  sposta(i, matrice) { if (i < 0) return; matrice.toArray(this.mat.image.data, i * 16); this.mat.needsUpdate = true; }
  togli(i) { if (i < 0) return; const g = this.memoria.get(i); if (!g) return; const p = g.voci.indexOf(i); if (p >= 0) g.voci.splice(p, 2); g.liste = null; this.memoria.delete(i); this.vuoti.push(i); this.sporco = true; }
  togliPezzo(pezzo) { for (const [k, g] of this.gruppi) if (g.pezzo === pezzo) { for (let i = 0; i < g.voci.length; i += 2) { this.vuoti.push(g.voci[i]); this.memoria.delete(g.voci[i]); } this.gruppi.delete(k); } this.pieno = false; this.sporco = true; }
  /** da chiamare quando la telecamera si e' mossa di qualche metro: sceglie i livelli */
  aggiorna(p) {
    if (!this.sporco && this.ultima && this.ultima.distanceToSquared(p) < 9) return; (this.ultima ||= new THREE.Vector3()).copy(p); this.sporco = false; const D = this.o.distanze;
    for (const g of this.gruppi.values()) { const d = g.box.distanceToPoint(p); let l = 0; while (l < D.length && d > D[l]) l++; if (l === g.liv && g.liste) continue; g.liv = l; g.liste = new Map(); if (l >= D.length) continue; for (let i = 0; i < g.voci.length; i += 2) for (const { r, start, count } of g.voci[i + 1].liv[l]) { let q = g.liste.get(r); if (!q) g.liste.set(r, q = []); q.push(start, count, g.voci[i]); } }
  }
  #riempi(rete, cam, ombra) {
    const b = rete.b, S = b._multiDrawStarts, C = b._multiDrawCounts, I = b._indirectTexture.image.data, max = S.length; let n = 0; _f.setFromProjectionMatrix(_m.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse), cam.coordinateSystem, cam.reversedDepth);
    for (const g of this.gruppi.values()) { const q = g.liste?.get(rete); if (!q || (ombra && !this.o.ombre[g.liv]) || !_f.intersectsBox(g.box)) continue; for (let i = 0; i < q.length && n < max; i += 3) { S[n] = q[i]; C[n] = q[i + 1]; I[n] = q[i + 2]; n++; } }
    b._multiDrawCount = n; b._indirectTexture.needsUpdate = true;
  }
  mostra(v) { for (const r of this.reti) r.b.visible = v; }
}
