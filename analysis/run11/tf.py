from common import *
X,_=sf.read(L+'/capture/stimulus.wav',always_2d=True)
S0,SN=396002,120000
def tf(y, ch, x=X, s0=S0, sn=SN, tail=48000):
    n=sn+tail; xs=x[s0:s0+sn,ch]; ys=y[s0:s0+n,ch]
    N=1<<int(np.ceil(np.log2(n)))
    Xf=np.fft.rfft(xs,N); Yf=np.fft.rfft(ys,N); f=np.fft.rfftfreq(N,1/FS)
    return f, Yf/(Xf+1e-12*np.abs(Xf).max())
def third(f,H,centers=None):
    if centers is None: centers=1000*2**(np.arange(-15,15)/3)
    out=[]
    for c in centers:
        m=(f>=c*2**(-1/6))&(f<c*2**(1/6)); out.append(10*np.log10(np.mean(np.abs(H[m])**2)) if m.any() else np.nan)
    return np.array(centers), np.array(out)
