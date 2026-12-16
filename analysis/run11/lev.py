from common import *
def tone_stats(y, p0, f0, ch):
    x=y[p0+48000:p0+90000,ch]; N=len(x); w=np.hanning(N); X=np.abs(np.fft.rfft(x*w))*2/np.sum(w); f=np.fft.rfftfreq(N,1/FS)
    k=int(round(f0*N/FS)); fund=np.sqrt(np.sum(X[k-3:k+4]**2))
    m=np.ones(len(X),bool); m[k-6:k+7]=False; m[f<30]=False; m[f>21000]=False
    res=np.sqrt(np.sum(X[m]**2)/2)  # rms of the rest
    lines={}
    for h in range(2,8):
        fh=(h*f0)%FS; fh=FS-fh if fh>FS/2 else fh
        kh=int(round(fh*N/FS))
        if 30<fh<21000: lines[h]=(fh, db(np.sqrt(np.sum(X[kh-3:kh+4]**2))/fund))
    return db(fund/np.sqrt(2)), db(res)-db(fund/np.sqrt(2)), lines
