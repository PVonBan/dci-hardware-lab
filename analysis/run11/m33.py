import numpy as np
from common import *
import tf as TFA
C3=1000*2**(np.arange(-15,15)/3); m=(C3>=40)&(C3<=14000)
def H(y): return np.array([TFA.third(*TFA.tf(y,ch))[1] for ch in (0,1)])
def ob(k,p): return np.fromfile('ours/%s/%03d.f32'%(k,p),np.float32).reshape(-1,2).astype(float)
u0=H(unit('r4A-101-std.wav')); o0=H(ob('A18',101)); p0=H(ob('Astd',101)) if False else None
for p in list(range(102,118))+list(range(119,125)):
    f='r4A-%03d-std.wav'%p if p not in (123,) else 'r4A-123-std-rep3.wav'
    ref=101 if p<118 else 118
    du=(H(unit(f))-H(unit('r4A-%03d-std.wav'%ref)))[0][m]
    dn=(H(ob('A18',p))-H(ob('A18',ref)))[0][m]
    try: dold=(H(ours('A','std',p))-H(ours('A','std',ref)))[0][m]
    except Exception: dold=dn*np.nan
    e=du-dn; e0=du-dold
    print(p,'1.8.0 rms %.2f max %.2f | 1.7.5 rms %.2f max %.2f'%(np.sqrt(np.mean(e**2)),abs(e).max(),np.sqrt(np.nanmean(e0**2)),np.nanmax(abs(e0))))
