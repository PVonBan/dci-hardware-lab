import numpy as np, soundfile as sf, sys
from common import *
import modmap
def track(y, kind):
    xp,_=sf.read('stim/%s.wav'%kind,always_2d=True); s0,n=seg(kind,kind)
    t,cs,G=modmap.bandmap(y,xp,s0,n-48000,0,nfft=2048,hop=480,avg=4)
    mm=(cs>250)&(cs<6000); Gm=G[:,mm]-np.nanmedian(G[:,mm],0); ok=np.isfinite(Gm).all(1); Gm=Gm[ok]; t=t[ok]
    tr=np.log2(cs[mm][np.argmin(Gm,1)]); return t,tr,cs[mm],Gm
def period(t,tr,Gm,maxlag):
    D=Gm-Gm.mean(0); dt=t[1]-t[0]; L=int(maxlag/dt)
    ac=np.array([np.sum(D[:len(D)-k]*D[k:])/np.sqrt(np.sum(D[:len(D)-k]**2)*np.sum(D[k:]**2)) for k in range(1,L)])
    lag=np.arange(1,L)*dt; i=np.argmax(ac<0.2); j=i+np.argmax(ac[i:]); return lag[j],ac[j]
if __name__=='__main__':
    for p,r in ((101,1),(102,5),(103,10),(104,20),(105,30),(106,46),(107,60),(108,70),(109,85),(110,100)):
        k='phlong' if r<=20 else 'pnoise'
        y=unit('r4C-%03d-%s.wav'%(p,k)); t,tr,cs,Gm=track(y,k)
        per,ac=period(t,tr,Gm, 25 if k=='phlong' else 9)
        lo,hi=2**np.percentile(tr,5),2**np.percentile(tr,95)
        print('Rate %3d: period %.2f s (%.3f Hz, ac %.2f) notch %d-%d Hz'%(r,per,1/per,ac,lo,hi))
