import numpy as np, soundfile as sf, sys
from scipy.signal import hilbert, medfilt, butter, sosfiltfilt
from common import *
xs,_=sf.read(L+'/run11/stim/sweepm12.wav',always_2d=True)
def env(y):
    n=min(len(y),len(xs)); y=y[:n].mean(1)
    e=np.abs(hilbert(y)); s=butter(2,30,fs=FS,output='sos'); e=sosfiltfilt(s,e)
    ex=np.abs(hilbert(xs[:n].mean(1))); ex=sosfiltfilt(s,ex)
    d=db(e)-db(ex)
    d=d[::480]  # 100 Hz
    return d
def per(d,t0=2.0,t1=14.0):
    seg=d[int(t0*100):int(t1*100)]; seg=seg-medfilt(seg,301)
    seg=seg-seg.mean(); ac=np.correlate(seg,seg,'full')[len(seg)-1:]; ac/=ac[0]
    lag=np.arange(len(ac))/100
    # first peak after first trough
    i=np.argmax(ac<0) ; j=i+np.argmax(ac[i:min(len(ac),i+800)])
    return lag[j], ac[j]
for f in sys.argv[1:]:
    y=unit(f) if f.startswith('r4') else np.fromfile(f,np.float32).reshape(-1,2).astype(float)
    d=env(y); print(f, 'period %.2f s (ac %.2f)'%per(d))
