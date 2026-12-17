import numpy as np, sys
from scipy.signal import welch
from scipy.optimize import minimize
from common import *
from rot import rend
s0=seg('antiphase','inphase')[0]; u=unit('r4B-100-antiphase.wav')
f,Pu=welch(u[s0+24000:s0+264000,1],FS,nperseg=16384)
C3=1000*2**(np.arange(-10,14)/3); C3=C3[(C3>=100)&(C3<=10000)]
def bands(P): return np.array([10*np.log10(P[(f>=x*2**-(1/6))&(f<x*2**(1/6))].sum()) for x in C3])
bu=bands(Pu)
Q0=[1.6]*4+[2.2]*4
def run(v):
    tr=v[:8]; q=list(Q0); q[0]=v[8]; q[7]=v[9]
    env={'T_VHOLD':'10','T_VBG':','.join('%.3f'%x for x in tr),'T_VQ':','.join('%.3f'%max(0.3,x) for x in q)}
    o=rend('B','antiphase',100,env); _,Po=welch(o[s0+24000:s0+264000,1],FS,nperseg=16384)
    e=bu-bands(Po); return e
best=[1e9,None]
def cost(v):
    e=run(v); c=np.mean(e**2)
    if c<best[0]: best[0]=c; best[1]=v.copy(); print('%.3f'%np.sqrt(c),' '.join('%.2f'%x for x in v),flush=True)
    return c
r=minimize(cost,np.array([0]*8+[1.6,2.2],float),method='Powell',options={'maxfev':260,'xtol':0.05,'ftol':1e-3})
e=run(best[1]); print('final third-oct errors',' '.join('%.1f'%x for x in e))
