import numpy as np, soundfile as sf, sys, warnings
warnings.filterwarnings('ignore')
from common import *
import modmap
def rate(y,kind):
    xp,_=sf.read('stim/%s.wav'%kind,always_2d=True); s0,n=seg(kind,kind)
    t,cs,G=modmap.bandmap(y,xp,s0,n-48000,0,nfft=2048,hop=480,avg=4)
    mm=(cs>300)&(cs<5000); G=G[:,mm]; G=G[np.isfinite(G).all(1)]
    D=G-G.mean(0); N=len(D); F=np.abs(np.fft.rfft(D*np.hanning(N)[:,None],16*N,axis=0)).sum(1); fr=np.fft.rfftfreq(16*N,0.01)
    m=(fr>0.03)&(fr<12); fr=fr[m]; F=F[m]
    # fundamental: the lowest strong peak (>= 50 % of the max)
    pk=[i for i in range(1,len(F)-1) if F[i]>F[i-1] and F[i]>=F[i+1] and F[i]>=0.5*F.max()]
    return fr[pk[0]], fr[np.argmax(F)]
if __name__=='__main__':
    src=sys.argv[1] if len(sys.argv)>1 else 'unit'
    for p,r in ((101,1),(102,5),(103,10),(104,20),(105,30),(106,46),(107,60),(108,70),(109,85),(110,100)):
        k='phlong' if r<=20 else 'pnoise'
        y=unit('r4C-%03d-%s.wav'%(p,k)) if src=='unit' else np.fromfile('ours/R_C%s/%03d.f32'%(k,p),np.float32).reshape(-1,2).astype(float)
        f0,fm=rate(y,k); print('Rate %3d: lowest strong %.3f Hz, max %.3f Hz | flanger law x0.94 %.3f'%(r,f0,fm,0.94*0.0704*np.exp(0.052*(max(1,r)-5))))
