import numpy as np, sys
from common import *
from rot import rend
for spec in sys.argv[1:]:
    env=dict(kv.split('=') for kv in spec.split(',') if kv)
    for p in (35,):
        u=unit('r4B-%03d-levser.wav'%p); o=rend('B','levser',p,env); r=[]
        for s,p0,n in SEG['levser']['segments']:
            if s=='burst': continue
            lu=db(rms(u[p0+12000:p0+108000])).mean(); lo=db(rms(o[p0+12000:p0+108000])).mean()
            r.append('%s %.1f/%.1f'%(s[3:],lu+int(s[3:]),lu-lo))
        print(spec[:20],p,'gain unit / u-o:',' '.join(r))
    s,p0,n=[x for x in SEG['levser']['segments'] if x[0]=='burst'][0]
    print('burst seg',p0/48000,n/48000)
