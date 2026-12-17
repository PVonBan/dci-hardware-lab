import numpy as np, sys, warnings
warnings.filterwarnings('ignore')
from common import *
from rend import rend
import tf as TFA
from lv import gains
C3=1000*2**(np.arange(-15,15)/3); m=(C3>=60)&(C3<=16000)
def th(y): return np.mean([TFA.third(*TFA.tf(y,c))[1] for c in (0,1)],0)
U101,U104=th(unit('r4A-101-std.wav')),th(unit('r4A-104-std.wav'))
g102=gains(unit('r4A-102-levser.wav'))
for spec in sys.argv[1:]:
    env=dict(kv.split('=') for kv in spec.split(',') if kv)
    d=(U101-U104)-(th(rend('A','std',101,env))-th(rend('A','std',104,env)))
    e=g102-gains(rend('A','levser',102,env))
    print(spec,'edge/dir shape err rms %.2f [%s] | 102 levser u-o %s'%(np.sqrt(np.mean(d[m]**2)),' '.join('%.1f'%x for x in d[3:28:3]),' '.join('%.1f'%x for x in e[::2])))
