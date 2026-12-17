import numpy as np, sys
from common import *
import tf as TFA
from rot import rend
C3=1000*2**(np.arange(-15,15)/3); m=(C3>=80)&(C3<=16000)
u=unit('r4A-118-std.wav')
def tfir(y,ch):
    f,H=TFA.tf(y,ch); _,t=TFA.third(f,H); ir=np.fft.irfft(H); return t, ir
W=[(0,25),(25,50),(50,100),(100,200),(200,400),(400,800)]
def tw(ir):
    e=ir**2; return np.array([10*np.log10(e[int(a*48):int(b*48)].sum()+1e-20) for a,b in W])
U=[tfir(u,c) for c in (0,1)]; Ut=np.mean([x[0] for x in U],0); Uw=np.mean([tw(x[1]) for x in U],0)
def ev(env):
    o=rend('A','std',118,env); O=[tfir(o,c) for c in (0,1)]
    return Ut-np.mean([x[0] for x in O],0), Uw-np.mean([tw(x[1]) for x in O],0)
if __name__=='__main__':
    for spec in sys.argv[1:]:
        env=dict(kv.split('=') for kv in spec.split(',') if kv)
        d,w=ev(env)
        print(spec,'| third u-o (100,200,400,800,1.6k,3.15k,6.3k,12.5k):',' '.join('%.1f'%d[i] for i in [5,8,11,14,17,20,23,26]),'| time u-o',' '.join('%.1f'%x for x in w))
