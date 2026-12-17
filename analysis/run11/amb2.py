import numpy as np, sys
from common import *
import tf2 as T2, tf as TFA
from rot import rend
C=1000*2**(np.arange(-15,15)/3); sel=[5,8,11,14,17,20,23,26]
for spec in sys.argv[1:]:
    env=dict(kv.split('=') for kv in spec.split(',') if kv); out=[]
    for p in (35,36,37):
        u=unit('r4B-%03d-sweepm12.wav'%p); o=rend('B','sweepm12',p,env)
        du=np.mean([T2.sweepbands(u,c)[1] for c in (0,1)],0); do=np.mean([T2.sweepbands(o,c)[1] for c in (0,1)],0)
        d=du-do; mm=(C>=80)&(C<=16000)
        out.append('%d mean %.1f rms %.1f [%s]'%(p,np.mean(d[mm]),np.sqrt(np.mean(d[mm]**2)),' '.join('%.1f'%d[i] for i in sel)))
    print(spec[:30],' || '.join(out))
