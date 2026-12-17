import numpy as np, sys
from scipy.signal import welch
from common import *
from rot import rend
c=np.array([125,250,500,1000,2000,4000,8000.])
s0=seg('antiphase','inphase')[0]; u=unit('r4B-100-antiphase.wav')
f,Pu=welch(u[s0+24000:s0+264000,1],FS,nperseg=16384)
ui=unit('r4B-100-labimp.wav')
for spec in sys.argv[1:]:
    env=dict(kv.split('=',1) for kv in spec.split(';') if kv)
    o=rend('B','antiphase',100,env); _,Po=welch(o[s0+24000:s0+264000,1],FS,nperseg=16384)
    d=[10*np.log10(Pu[(f>=x/np.sqrt(2))&(f<x*np.sqrt(2))].sum()/Po[(f>=x/np.sqrt(2))&(f<x*np.sqrt(2))].sum()) for x in c]
    lv=db(rms(u[s0+24000:s0+264000]))-db(rms(o[s0+24000:s0+264000]))
    oi=rend('B','labimp',100,env); p0=seg('labimp','imp_r1')[0]
    print('%-40s oct u-o'%spec[:40],' '.join('%5.1f'%v for v in d),' lvl %.1f/%.1f'%tuple(lv),' imp pk u %.0f o %.0f'%(db(np.abs(ui[p0:p0+48000]).max()),db(np.abs(oi[p0:p0+48000]).max())))
