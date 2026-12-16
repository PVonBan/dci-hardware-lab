from common import *
def tfw(y, x, ch, n=None):
    n=n or len(x); N=1<<int(np.ceil(np.log2(n+48000)))
    Xf=np.fft.rfft(x[:,ch],N); Yf=np.fft.rfft(y[:n+48000,ch],N); f=np.fft.rfftfreq(N,1/FS)
    return f, Yf/(Xf+1e-9*np.abs(Xf).max())
def third(f,H,centers=None):
    if centers is None: centers=1000*2**(np.arange(-15,15)/3)
    return np.array(centers), np.array([10*np.log10(np.mean(np.abs(H[(f>=c*2**(-1/6))&(f<c*2**(1/6))])**2)) for c in centers])
XS,_=sf.read(L+'/run11/stim/sweepm12.wav',always_2d=True)
def sweepbands(y,ch): return third(*tfw(y,XS,ch,len(XS)-48000))
