import numpy as np
from scipy.optimize import minimize
from amb import *
def prof(ir): e=ir**2; return np.array([10*np.log10(e[a*48:(a+10)*48].sum()+1e-20) for a in range(10,200,10)])
Up=np.mean([prof(x[1]) for x in U],0)
names=['T_ASH','T_AF','T_AW','T_AHS','T_AHF','T_ART']
best=[1e9]
def cost(v):
    env={k:'%.4f'%x for k,x in zip(names,v)}; env.update({'T_AER':'0.207','T_ATAIL':'0.254','T_ADH':'48000','T_ADR':'1'})
    o=rend('A','std',118,env); O=[tfir(o,c) for c in (0,1)]
    d=(Ut-np.mean([x[0] for x in O],0))[m]; p=Up-np.mean([prof(x[1]) for x in O],0); p=p-p.mean()
    c=np.mean(d**2)+0.5*np.mean(p**2)
    if c<best[0]: best[0]=c; print('%.2f tf %.2f time %.2f'%(c,np.sqrt(np.mean(d**2)),np.sqrt(np.mean(p**2))),' '.join('%s=%.3f'%(k,x) for k,x in zip(names,v)),flush=True)
    return c
r=minimize(cost,np.array([19.85,118.7,0.6,4,3000,1.09]),method='Powell',options={'maxfev':150,'xtol':0.02,'ftol':1e-3})
