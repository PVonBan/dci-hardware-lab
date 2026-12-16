from common import *
def bandmap(y,x,s0,n,ch,nfft=2048,hop=512,avg=8):
    w=np.hanning(nfft); f=np.fft.rfftfreq(nfft,1/FS)
    cs=125*2**(np.arange(0,37)/6); cs=cs[cs<12000]
    rows=[]
    for i in range(s0,s0+n-nfft,hop):
        X=np.fft.rfft(x[i:i+nfft,ch]*w); Y=np.fft.rfft(y[i:i+nfft,ch]*w)
        rows.append([ (np.sum(np.abs(Y[(f>=c*2**-(1/12))&(f<c*2**(1/12))])**2), np.sum(np.abs(X[(f>=c*2**-(1/12))&(f<c*2**(1/12))])**2)) for c in cs])
    R=np.array(rows); k=np.ones(avg)
    num=np.apply_along_axis(lambda v: np.convolve(v,k,'valid'),0,R[:,:,0]); den=np.apply_along_axis(lambda v: np.convolve(v,k,'valid'),0,R[:,:,1])
    G=10*np.log10(num/den); t=np.arange(G.shape[0])*hop/FS
    return t,cs,G
def summary(t,cs,G):
    D=G-G.mean(0); N=G.shape[0]; F=np.abs(np.fft.rfft(D*np.hanning(N)[:,None],16*N,axis=0)).sum(1); fr=np.fft.rfftfreq(16*N,t[1]-t[0])
    m=(fr>0.08)&(fr<8); r=fr[m][np.argmax(F[m])]
    return r, G.mean(0), G.std(0)
