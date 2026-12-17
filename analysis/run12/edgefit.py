import numpy as np, sys
from scipy.optimize import minimize
from common import *
from rend import rend
from lv import gains, burst, S
LV=np.array([int(s[0][3:]) for s in S])
P=[101,107,108,109,110,111,112,116,117]
U={p:gains(unit('r4A-%03d-levser.wav'%p)) for p in P}
UB={p:np.array(burst(unit('r4A-%03d-levser.wav'%p)))[1:4] for p in (101,110,111,112)}
names=['T_EG0','T_ETO','T_ETK','T_ESL','T_EKN','T_ER0','T_ER50','T_ER100']
best=[1e9]
def ev(v):
    env={k:'%.4f'%x for k,x in zip(names,v)}; e=[]; eb=[]
    for p in P:
        y=rend('A','levser',p,env); g=gains(y); u=U[p]
        closed=(u-LV)<-80   # unit output below -80 dBFS: closed
        d=np.where(closed, np.maximum(0,(g-LV)-(-80))/2, u-g)   # closed: only penalise ours being audible
        e.append(d)
        if p in UB: eb.append(UB[p]-np.array(burst(y))[1:4])
    return np.concatenate(e), np.concatenate(eb)
def cost(v):
    e,b=ev(v); c=np.mean(e**2)+0.3*np.mean(b**2)
    if c<best[0]: best[0]=c; print('%.2f lv %.2f burst %.2f'%(c,np.sqrt(np.mean(e**2)),np.sqrt(np.mean(b**2))),' '.join('%s=%.3f'%(k,x) for k,x in zip(names,v)),flush=True)
    return c
if __name__=='__main__':
    x0=np.array([-17.15,-31.0,0.19,0.6,12,15,45,1500])
    bnd=[(-40,0),(-60,-10),(0.05,0.5),(0.1,1.5),(0,30),(2,60),(10,300),(100,10000)]
    minimize(cost,x0,method='Powell',bounds=bnd,options={'maxfev':140,'xtol':0.05,'ftol':2e-3})
