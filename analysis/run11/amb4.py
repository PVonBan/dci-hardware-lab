import numpy as np, sys
from common import *
from rot import rend
from scipy.signal import welch
a0=seg('antiphase','inphase')[0]; b0=seg('antiphase','antiphase')[0]
u=unit('r4B-035-antiphase.wav')
lv=lambda y,s: db(rms(y[s+24000:s+144000]))
def oct(y,s):
    f,P=welch(y[s+24000:s+264000],FS,nperseg=8192,axis=0); return np.array([[10*np.log10(P[(f>=c/1.41)&(f<c*1.41),ch].sum()) for c in (63,125,250,500,1000,2000,4000,8000)] for ch in (0,1)])
print('unit anti-in per oct L',' '.join('%.1f'%x for x in (oct(u,b0)-oct(u,a0))[0]))
for spec in sys.argv[1:]:
    env=dict(kv.split('=') for kv in spec.split(',') if kv); o=rend('B','antiphase',35,env)
    print(spec[:40],'anti-in %.1f/%.1f'%tuple(lv(o,b0)-lv(o,a0)),'oct L',' '.join('%.1f'%x for x in (oct(o,b0)-oct(o,a0))[0]))
