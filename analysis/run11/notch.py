from common import *
def track(y,x,s0,n,ch,nfft=4096,hop=1024,avg=4,fmin=150,fmax=8000):
    w=np.hanning(nfft); f=np.fft.rfftfreq(nfft,1/FS); m=(f>=fmin)&(f<=fmax)
    Sxy=[];Sxx=[]
    for i in range(s0,s0+n-nfft,hop):
        X=np.fft.rfft(x[i:i+nfft,ch]*w); Y=np.fft.rfft(y[i:i+nfft,ch]*w); Sxy.append(Y*np.conj(X)); Sxx.append(np.abs(X)**2)
    Sxy=np.array(Sxy); Sxx=np.array(Sxx); k=np.ones(avg)/avg
    H=np.array([np.convolve(np.abs(Sxy[:,j]),k,'same')/np.convolve(Sxx[:,j],k,'same') for j in range(Sxy.shape[1])]).T
    Hm=10*np.log10(H[:,m]+1e-20); fm=f[m]
    # smooth across freq (1/12 oct-ish) then lowest notch
    notch=fm[np.argmin(Hm,1)]; depth=Hm.max(1)-Hm.min(1)
    t=np.arange(len(notch))*hop/FS
    return t,notch,depth
def rate(t,v):
    v=np.log2(v); v=v-v.mean(); N=len(v); F=np.abs(np.fft.rfft(v*np.hanning(N),8*N)); fr=np.fft.rfftfreq(8*N,t[1]-t[0])
    m=(fr>0.05)&(fr<5); return fr[m][np.argmax(F[m])]
