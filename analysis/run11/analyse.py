#!/usr/bin/env python3
"""Run 11 against SSP-550 1.7.5: the five open items of MODEL_DECISIONS M27 (Phaser, Vocoder, ambience EQ, rotary
level, emphasis clipping). Run render.py first (renders the same stimuli with SSP550Test into ./ours), then:

  RUN11_LAB=<the Mac's ~/Downloads/RSP-550/lab, or a staged copy> python3 analyse.py [eq|clip|rotary|routing|phaser|vocoder]

Calibration: returns 7/8 latency 1133 samples, gain L -4.1 / R -4.6 dB (lab10.py, LAB10_CAL=78); run 11 checked it:
latency 1133 on the Large Hall 1 reference, the raw level of the same impulses within 0.2 dB of run 10.
"""
import sys
import numpy as np
from scipy.optimize import minimize
from scipy.signal import welch, hilbert, butter, sosfiltfilt
from common import *
from rbj import mag, shelf, peak
import tf as TFA, lev, modmap

C3 = 1000 * 2 ** (np.arange(-15, 15) / 3)


def eq():
    m = (C3 >= 40) & (C3 <= 14000)
    H = {}
    for p in list(range(101, 125)):
        u = unit('r4A-%03d-std.wav' % p)
        H[p] = [TFA.third(*TFA.tf(u, ch))[1] for ch in (0, 1)]
    print('Stereo Delay path, corner per step (RBJ shelf, Q 0.49 high / 0.47 low; mid: free f0 and Q)')
    tests = {102: ('hi', -10), 103: ('lo', -10), 104: ('hi', -3), 105: ('lo', -3), 106: ('hi', -1), 107: ('lo', -1), 108: ('hi', 1),
             109: ('lo', 1), 110: ('hi', 3), 111: ('lo', 3), 112: ('hi', 10), 113: ('lo', 10), 114: ('mid', -9), 115: ('mid', 9)}
    for p, (k, g) in tests.items():
        d = (np.mean(H[p], 0) - np.mean(H[101], 0))[m]
        if k == 'mid':
            r = minimize(lambda v: np.mean((mag(*peak(v[0], g, v[1]), C3[m]) - d) ** 2), [2000, 0.8], method='Nelder-Mead')
            print('  %d mid %+d: f0 %.0f Hz Q %.2f (rms %.3f dB)' % (p, g, r.x[0], r.x[1], np.sqrt(r.fun)))
        else:
            Q = 0.49 if k == 'hi' else 0.47
            r = minimize(lambda v: np.mean((mag(*shelf(v[0], g, Q, k == 'hi'), C3[m]) - d) ** 2), [3000 if k == 'hi' else 400], method='Nelder-Mead')
            print('  %d %s %+d: corner %.0f Hz (rms %.3f dB)' % (p, k, g, r.x[0], np.sqrt(r.fun)))
    for p in (116, 117):
        d = (np.mean(H[p], 0) - np.mean(H[101], 0))[m]; print('  %d Total: %.2f dB (spread %.2f)' % (p, d.mean(), d.std()))
    print('Ambience effect-only +-6 (left; A123 right had a dropout): delay-path shapes against 1.7.5\'s fixed ones')
    model = {119: shelf(2789, -6, 0.49, 1), 120: shelf(5344, 6, 0.49, 1), 121: shelf(568, -6, 0.47, 0), 122: shelf(284, 6, 0.47, 0), 123: peak(1978, -6, 0.70), 124: peak(1978, 6, 1.00)}
    old = {119: shelf(3842, -6, 0.49, 1), 120: shelf(3842, 6, 0.49, 1), 121: shelf(394, -6, 0.47, 0), 122: shelf(394, 6, 0.47, 0), 123: peak(2000, -6, 0.98), 124: peak(2000, 6, 0.79)}
    for p in model:
        du = (H[p][0] - H[118][0])[m]; e1 = du - mag(*model[p], C3[m]); e0 = du - mag(*old[p], C3[m])
        print('  %d: delay-path shapes rms %.2f dB (max %.2f) | 1.7.5 rms %.2f (max %.2f)' % (p, np.sqrt(np.mean(e1 ** 2)), abs(e1).max(), np.sqrt(np.mean(e0 ** 2)), abs(e0).max()))
    o = ours('A', 'std', 118); _, ho = TFA.third(*TFA.tf(o, 0))
    sel = [100, 200, 400, 800, 1600, 3150, 6300, 12500]; idx = [int(np.argmin(abs(C3 - s))) for s in sel]
    print('Ambience effect-only flat, unit - ours (dB) at', sel, ':', ' '.join('%.1f' % (H[118][0][i] - ho[i]) for i in idx))


def clip():
    for p, nm in ((1, 'Large Hall 1'), (58, 'Shimmer'), (50, 'Wide Chorus')):
        u = unit('r4B-%03d-levserhf.wav' % p)
        print('==', nm, '10 kHz level series: input dBFS, per channel output peak (plug-in scale) and residual dBc')
        for s, p0, n in SEG['levserhf']['segments']:
            r = [lev.tone_stats(u, p0, 10000, ch) for ch in (0, 1)]; pk = db(np.abs(u[p0 + 48000:p0 + 90000]).max(0))
            print('  in %3d  L pk %5.1f rest %6.1f | R pk %5.1f rest %6.1f' % (-int(s[2:]), pk[0], r[0][1], pk[1], r[1][1]))


def rotary():
    for b, p, nm in (('B', 87, 'Soft Rotary slow'), ('C', 128, 'Soft Rotary fast')):
        u = unit('r4%s-%03d-tonelv.wav' % (b, p)); o = ours(b, 'tonelv', p)
        for s, p0, n in SEG['tonelv']['segments']:
            lu = db(rms(u[p0 + 24000:p0 + 180000])); lo = db(rms(o[p0 + 24000:p0 + 180000]))
            print('  %-17s %-12s unit %6.1f/%6.1f ours %6.1f/%6.1f' % (nm, s, lu[0], lu[1], lo[0], lo[1]))
    def bands(y):
        f, P = welch(y[:734400], FS, nperseg=8192, axis=0); P = P.mean(1); c = np.array([63, 125, 250, 500, 1000, 2000, 4000, 8000, 12500.])
        return np.array([10 * np.log10(P[(f >= x / np.sqrt(2)) & (f < x * np.sqrt(2))].mean()) for x in c])
    u1, u2 = bands(unit('r4B-087-musichi.wav')), bands(unit('r4C-128-musichi.wav')); o1, o2 = bands(ours('B', 'musichi', 87)), bands(ours('C', 'musichi', 128))
    print('  music, fast - slow, octaves 63 Hz..12.5 kHz: unit', ' '.join('%.1f' % v for v in u2 - u1), '| ours', ' '.join('%.1f' % v for v in o2 - o1))


def routing():
    a0 = seg('antiphase', 'inphase')[0]; b0 = seg('antiphase', 'antiphase')[0]
    for p in (70, 73, 76, 100, 35, 86, 87):
        u = unit('r4B-%03d-antiphase.wav' % p); o = ours('B', 'antiphase', p)
        lv = lambda y, s0: db(rms(y[s0 + 24000:s0 + 144000]))
        print('  %3d anti - in: unit %6.1f/%6.1f ours %6.1f/%6.1f' % (p, *(lv(u, b0) - lv(u, a0)), *(lv(o, b0) - lv(o, a0))))


def phaser():
    xp, _ = sf.read(L + '/run11/stim/pnoise.wav', always_2d=True); s0, n = seg('pnoise', 'pnoise')
    for who, y in (('unit', unit('r4B-070-pnoise.wav')), ('ours', ours('B', 'pnoise', 70))):
        t, cs, G = modmap.bandmap(y, xp, s0, 8 * 48000, 0, nfft=2048, hop=480, avg=4)
        mm = (cs > 300) & (cs < 4000); Gm = G[:, mm] - np.nanmedian(G[:, mm], 0); tr = cs[mm][np.nanargmin(Gm, 1)]
        print('  Light Phaser %s: deepest notch every 0.1 s:' % who, ' '.join('%d' % v for v in tr[::10][:40]))


def vocoder():
    s0 = seg('antiphase', 'inphase')[0]
    u = unit('r4B-100-antiphase.wav'); o = ours('B', 'antiphase', 100)
    f, Pu = welch(u[s0 + 24000:s0 + 264000, 1], FS, nperseg=16384); _, Po = welch(o[s0 + 24000:s0 + 264000, 1], FS, nperseg=16384)
    c = np.array([125, 250, 500, 1000, 2000, 4000, 8000.])
    d = [10 * np.log10(Pu[(f >= x / np.sqrt(2)) & (f < x * np.sqrt(2))].sum() / Po[(f >= x / np.sqrt(2)) & (f < x * np.sqrt(2))].sum()) for x in c]
    print('  Vocoder S.Tooth on pink noise (right), unit - ours per octave', list(c.astype(int)), ' '.join('%.1f' % v for v in d))
    print('  level unit - ours (L/R): %.1f / %.1f dB' % tuple(db(rms(u[s0 + 24000:s0 + 264000])) - db(rms(o[s0 + 24000:s0 + 264000]))))


if __name__ == '__main__':
    for k in (sys.argv[1:] or ['eq', 'clip', 'rotary', 'routing', 'phaser', 'vocoder']):
        print('#####', k); globals()[k]()
