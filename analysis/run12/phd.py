import numpy as np, warnings, sys
warnings.filterwarnings('ignore')
from common import *
import tf as TFA
from phr import track
def notches(y):
    f,H=TFA.tf(y,0); m=(f>100)&(f<15000); f=f[m]; d=20*np.log10(np.abs(H[m])+1e-12)
    k=200; sm=np.convolve(d,np.ones(k)/k,'same'); fl=np.log2(f)
    # local minima of a log-frequency-smoothed curve
    g=np.interp(np.linspace(fl[0],fl[-1],600),fl,d); g=np.convolve(g,np.ones(5)/5,'same')
    gf=2**np.linspace(fl[0],fl[-1],600)
    mins=[(gf[i],g[i]) for i in range(3,597) if g[i]<g[i-1] and g[i]<=g[i+1] and g[i]<np.median(g)-6]
    return mins
src=sys.argv[1] if len(sys.argv)>1 else 'unit'
for p,m in ((114,0),(115,50),(116,100)):
    y=unit('r4C-%03d-std.wav'%p) if src=='unit' else np.fromfile('ours/R_Cstd/%03d.f32'%p,np.float32).reshape(-1,2).astype(float)
    print(src,'Manual %3d (Depth 0): notches'%m,' '.join('%d Hz (%.0f dB)'%(a,b) for a,b in notches(y)))
for p,d in ((111,0),(112,25),(106,47),(113,100)):
    y=unit('r4C-%03d-pnoise.wav'%p) if src=='unit' else np.fromfile('ours/R_Cpnoise/%03d.f32'%p,np.float32).reshape(-1,2).astype(float)
    t,tr,cs,Gm=track(y,'pnoise'); print(src,'Depth %3d: deepest notch 5-95 %% range %d-%d Hz'%(d,2**np.percentile(tr,5),2**np.percentile(tr,95)))
