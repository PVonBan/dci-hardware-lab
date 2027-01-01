# The plug-in itself against the recording, on the Mac that has it:
#   ConvolverHarness --motionrender plug.wav ;  python3 compare.py <lab capture folder> plug.wav
# Nothing is fitted but one level per strike and side (the recorder's left return sagged) and the recorder's constant 0.488-sample skew.
import sys,numpy as np,soundfile as sf
from scipy.signal import butter,sosfiltfilt
FS=48000; y,_=sf.read(sys.argv[1]+'/run10/r4A-116-labimp.wav',always_2d=True); y=y[1133:]; p,_=sf.read(sys.argv[2],always_2d=True); n=72000
def band(lo,hi,nm):
    s=butter(4,[lo,hi],'bp',fs=FS,output='sos'); r=[]
    for k,a in enumerate((48000,384000,737760,1112640)):
        Y=sosfiltfilt(s,y[a-4800:a+n],axis=0)[4800:]; P=sosfiltfilt(s,np.pad(p[k*n:(k+1)*n],((4800,0),(0,0))),axis=0)[4800:]; f=np.fft.rfftfreq(n); R=np.fft.irfft(np.fft.rfft(P[:,1])*np.exp(2j*np.pi*f*.488),n); P=np.stack([P[:,0],R],1)
        i=slice(960,57600); g=(P[i]*Y[i]).sum(0)/(P[i]**2).sum(0); e=Y[i]-P[i]*g; r.append(10*np.log10((e**2).sum(0)/(Y[i]**2).sum(0)))
    r=np.array(r); print('%-22s L %s R %s  all %.1f dB'%(nm,np.round(r[:,0],1).tolist(),np.round(r[:,1],1).tolist(),10*np.log10((10**(r/10)).mean())))
band(60,18000,'60 Hz-18 kHz'); band(300,6000,'300 Hz-6 kHz')
for a,b in ((60,250),(250,1000),(1000,4000),(4000,9000),(9000,16000)): band(a,b,'  %d-%d'%(a,b))
