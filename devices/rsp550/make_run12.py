#!/usr/bin/env python3
"""Run 12 (2026-12-17; owner 4:54 AM ET: "Put them on run 12 and hold 1.8 until 12 is completed"). SSP-550 1.8.0 waits on
it (dci-effects effects/SSP550/analysis/MODEL_DECISIONS M34, 1.8.0 section). Short and targeted, about 45 minutes; the
user loads two batches at the start (Bulk Load, as run 11) and confirms the restore at the end.

  python3 make_run12.py <backup.syx> <fields.tsv> <run11 stim dir> <out dir>

Batch A (Ambience, Edge + EQ path: what run 11 could not separate). Source Drum Ambience (35) unless named:
  Edge only (Edge Mix 100, Amb Mix 0, Amb Dir Lvl 0) on std, the 1 kHz level series + bursts, and anti-phase noise;
  Edge only with Amb Dir Lvl 100 (does the direct level carry the Edge output?); Edge off (the factory program with Edge
  Mix 0); direct only (Edge and Amb Mix 0); the factory program with the EQ flat; Edge Sens 0 / 25 / 50 / 100 and Edge
  Rel 0 / 50 / 100 on Edge only (the level law, attack and release); the effect-only Ambience of run 11's A118 on the
  level series and anti-phase noise (does the wet path itself depend on level?); Amb ER Lvl 0 / 100 effect-only; Jazz
  Club (36) and Live Sound (37) Edge only.
Batch C (phaser, the open part of M37): Light Phaser (70) at Rate 1 5 10 20 30 46 60 70 85 100 (the rate law over the
  whole range; Rate <= 20 on 30 s of periodic noise, the rest on run 11's 12 s), Depth 0 / 25 / 100 at Rate 46 (the
  depth law: our notches sweep 445-3563 Hz, the unit's 500-1800), Manual 0 / 50 / 100 at Depth 0 (static notches).
Z: Large Hall 1 labimp every 20 lines, as run 11."""
import json, os, sys, shutil
import numpy as np, soundfile as sf

BACKUP, FIELDS, RUN11STIM, OUT = sys.argv[1:5]
FS = 48000
STIM = os.path.join(OUT, 'stim'); os.makedirs(STIM, exist_ok=True)
for f in os.listdir(RUN11STIM):
    if f.endswith(('.wav', '.txt')) or f == 'segments.json': shutil.copy(os.path.join(RUN11STIM, f), STIM)
segs = json.load(open(os.path.join(STIM, 'segments.json')))

def put(name, parts):
    out, table, pos = [], [], 0
    for seg, x, tail in parts:
        x = np.asarray(x, np.float64)
        if x.ndim == 1: x = np.stack([x, x], 1)
        n = len(x) + int(round(tail * FS))
        if seg: table.append([seg, pos, n])
        out.append(x); out.append(np.zeros((n - len(x), 2))); pos += n
    y = np.concatenate(out)
    sf.write(os.path.join(STIM, name + '.wav'), np.clip(y, -1, 1).astype(np.float32), FS, subtype='PCM_24')
    with open(os.path.join(STIM, name + '.txt'), 'w') as f:
        for s, p0, n in table: f.write('%s %d %d\n' % (s, p0, n))
    segs[name] = {'fs': FS, 'segments': table, 'length': len(y)}

rng = np.random.default_rng(1217)
def pink(n):
    w = rng.standard_normal(n); X = np.fft.rfft(w); f = np.fft.rfftfreq(n, 1 / FS); X[1:] /= np.sqrt(f[1:] / f[1]); X[0] = 0
    y = np.fft.irfft(X, n); return y / np.sqrt(np.mean(y ** 2))
# phlong: one 1 s period of pink noise 30 times, -20 dBFS (slow phaser rates: a 0.1 Hz LFO needs three periods)
per = pink(FS) * 10 ** (-20 / 20)
put('phlong', [(None, np.zeros((FS // 2, 2)), 0), ('phlong', np.tile(np.stack([per, per], 1), (30, 1)), 3.0)])
json.dump(segs, open(os.path.join(STIM, 'segments.json'), 'w'), indent=1)

# programs
d = open(BACKUP, 'rb').read(); P = {}; i = 0
while i + 106 <= len(d):
    if d[i] == 0xF0 and d[i + 1] == 0x41 and d[i + 4] == 0x12 and d[i + 105] == 0xF7 and d[i + 5] in (3, 4):
        n = d[i + 6] + 1 if d[i + 5] == 3 else d[i + 6] + 129; P[n] = bytearray(d[i + 8:i + 104]); i += 106
    else: i += 1
F = {}
for l in open(FIELDS):
    a, off, w, mn, mx, nm, full, vals = l.rstrip('\n').split('\t')
    if int(off) + int(w) > 96: continue
    F.setdefault(int(a), {})[nm] = (int(off), int(w), int(mn), int(mx), [float(v) for v in vals.split(',')])
def setv(p, alg, nm, value):
    off, w, mn, mx, vals = F[alg][nm]
    raw = mn + min(range(len(vals)), key=lambda j: abs(vals[j] - value))
    if w == 2: p[off] = raw & 0x7F; p[off + 1] = (raw >> 7) & 0x7F
    else: p[off] = raw
def getv(p, alg, nm):
    off, w, mn, mx, vals = F[alg][nm]
    raw = p[off] | (p[off + 1] << 7) if w == 2 else p[off]; return vals[raw - mn]
def named(p, name): q = bytearray(p); q[0:16] = name.ljust(16)[:16].encode(); return q
name = lambda n: P[n][0:16].decode().strip()
alg = lambda n: P[n][0x11]
def byalg(a, prefer=None):
    for n in ([prefer] if prefer else []) + sorted(P):
        if n in P and alg(n) == a and n <= 128: return n
    raise SystemExit('no factory program with algorithm %d' % a)
def eq_flat(p, a):
    for nm in ('EQ Hi', 'EQ Mid', 'EQ Lo', 'EQ Total'): setv(p, a, nm, 0)
def test(src, label, desc, kinds, **kv):
    a = alg(src); p = named(P[src], label[:16])
    for nm, v in kv.items(): setv(p, a, nm.replace('_', ' '), v)
    return (p, desc, kinds, src)

A, C = [], []
AM = 35
def amb(src, label, desc, kinds, **kv):
    a = alg(src); assert a == 15, (src, a); p = named(P[src], label)
    for nm, v in kv.items(): setv(p, a, nm.replace('_', ' '), v)
    if kv.get('Edge_Mix', 0) > 0: p[0x13] |= 2   # the Edge block on (Jazz Club has it off: blocks EQ + Ambience)
    A.append((p, desc, kinds, src))
EO = dict(Edge_Mix=100, Amb_Mix=0, Amb_Dir_Lvl=0)
amb(AM, 'T DA EDGE ONLY', 'Drum Ambience: Edge only (Edge Mix 100, Amb Mix 0, Amb Dir Lvl 0)', ['std', 'wav:levser', 'wav:antiphase'], **EO)
amb(AM, 'T DA EDGE+DIR', 'Drum Ambience: Edge Mix 100, Amb Mix 0, Amb Dir Lvl 100', ['std', 'wav:levser'], Edge_Mix=100, Amb_Mix=0, Amb_Dir_Lvl=100)
amb(AM, 'T DA EDGE OFF', 'Drum Ambience with Edge Mix 0 (else factory)', ['std', 'wav:levser', 'wav:antiphase'], Edge_Mix=0)
amb(AM, 'T DA DIR ONLY', 'Drum Ambience direct only (Edge Mix 0, Amb Mix 0)', ['std', 'wav:levser'], Edge_Mix=0, Amb_Mix=0)
amb(AM, 'T DA EQ FLAT', 'Drum Ambience with the EQ flat (else factory)', ['std', 'wav:levser'], EQ_Hi=0, EQ_Mid=0, EQ_Lo=0, EQ_Total=0)
for v in (0, 25, 50, 100): amb(AM, 'T DA EO SENS%d' % v, 'Drum Ambience Edge only, Edge Sens %d' % v, ['wav:levser'], Edge_Sens=v, **EO)
for v in (0, 50, 100): amb(AM, 'T DA EO REL%d' % v, 'Drum Ambience Edge only, Edge Rel %d' % v, ['wav:levser'], Edge_Rel=v, **EO)
FX = dict(EQ_Hi=0, EQ_Mid=0, EQ_Lo=0, EQ_Total=0, Amb_Dir_Lvl=0, Edge_Mix=0)
amb(AM, 'T AMB FX ONLY', 'Ambience effect only, EQ flat (as run 11 A118): level series and anti-phase', ['wav:levser', 'wav:antiphase'], **FX)
for v in (0, 100): amb(AM, 'T AMB ER%d' % v, 'Ambience effect only, EQ flat, Amb ER Lvl %d' % v, ['std'], Amb_ER_Lvl=v, **FX)
for src, nm in ((36, 'JC'), (37, 'LS')): amb(src, 'T %s EDGE ONLY' % nm, '%s: Edge only' % name(src), ['std', 'wav:levser'], **EO)
LP = 70
def ph(label, desc, kinds, **kv):
    a = alg(LP); assert a == 1; p = named(P[LP], label)
    for nm, v in kv.items(): setv(p, a, nm.replace('_', ' '), v)
    C.append((p, desc, kinds, LP))
rate = lambda r: F[1]['Rate'][4][r - F[1]['Rate'][2]]   # Rate code -> the field's value
for r in (1, 5, 10, 20, 30, 46, 60, 70, 85, 100):
    ph('T LP RATE%d' % r, 'Light Phaser at Rate %d (rate law)' % r, ['wav:phlong' if r <= 20 else 'wav:pnoise'], Rate=rate(r))
for d in (0, 25, 100): ph('T LP DEPTH%d' % d, 'Light Phaser Depth %d (depth law; Rate 46)' % d, ['wav:pnoise'], Depth=d)
for m in (0, 50, 100): ph('T LP MAN%d' % m, 'Light Phaser Depth 0, Manual %d (static notches)' % m, ['std'], Depth=0, Manual=m)
assert len(A) <= 28 and len(C) <= 28, (len(A), len(C))

def msg(n, p):
    body = bytes([3, n - 1, 0]) + bytes(p); sm = (128 - sum(body) % 128) % 128
    return bytes([0xF0, 0x41, 0, 0x38, 0x12]) + body + bytes([sm, 0xF7])
open(os.path.join(OUT, 'tests12A.syx'), 'wb').write(b''.join(msg(101 + k, p) for k, (p, _, _, _) in enumerate(A)))
open(os.path.join(OUT, 'tests12C.syx'), 'wb').write(b''.join(msg(101 + k, p) for k, (p, _, _, _) in enumerate(C)))
L, slots = [], {}
ref = ('Z', 1, 'wav:labimp', 'Reference (drift): Large Hall 1')
def add(row):
    L.append(row)
    k = len([r for r in L if r[0] != "Z"])
    if k and k % 20 == 0: L.append(ref)
add(ref)
for b, T in (('A', A), ('C', C)):
    for k, (p, desc, kinds, src) in enumerate(T):
        slots['%s%d' % (b, 101 + k)] = {'source': src, 'what': desc, 'kinds': kinds}
        for kind in kinds: add((b, 101 + k, kind, desc))
add(ref)
json.dump(slots, open(os.path.join(OUT, 'slots12.json'), 'w'), indent=1)
with open(os.path.join(OUT, 'plan12.txt'), 'w') as f:
    for b, n, k, desc in L: f.write('%s\t%d\t%s\t%s\n' % (b, n, k, desc))
STD = 16.75   # the std stimulus, seconds (capture/stimulus.wav)
tot = sum((segs[k[4:]]['length'] / FS if k.startswith('wav:') else STD) + 4 for _, _, k, _ in L)
print('%d lines, %d + %d test programs, about %.0f min of captures' % (len(L), len(A), len(C), tot / 60))
