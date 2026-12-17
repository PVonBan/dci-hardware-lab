import numpy as np, os, subprocess, sys
from common import *
import lev
from rot import rend
for spec in sys.argv[1:]:
    env=dict(kv.split('=') for kv in spec.split(',') if kv)
    out=[]
    for b,p in (('B',87),('C',128)):
        u=unit('r4%s-%03d-tonelv.wav'%(b,p)); o=rend(b,'tonelv',p,env)
        for s,p0,n in SEG['tonelv']['segments']:
            if not s.endswith('_20'): continue
            lu=db(rms(u[p0+24000:p0+180000])); lo=db(rms(o[p0+24000:p0+180000]))
            f0=int(s[4:-3]); ru=lev.tone_stats(u,p0,f0,0)[1]; ro=lev.tone_stats(o,p0,f0,0)[1]
            out.append('%s%d %s u-o %.1f/%.1f res u %+.0f o %+.0f'%(b,p,s,*(lu-lo),ru,ro))
    print(spec,' || '.join(out))
