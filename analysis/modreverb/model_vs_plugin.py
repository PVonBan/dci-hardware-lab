# The link between motionfit.py's model (read against the recording on the Mac) and the plug-in's own sound (rendered anywhere):
#   ConvolverHarness --motionrender plug.wav ; python3 model_vs_plugin.py "Drifting Hall.flac" plug.wav
import sys,numpy as np,soundfile as sf
from scipy.signal import butter,sosfiltfilt,resample_poly
FS=48000; U=16; S,_=sf.read(sys.argv[1],always_2d=True); p,_=sf.read(sys.argv[2],always_2d=True); n=72000; S=np.stack([S[:,0]+S[:,2],S[:,1]+S[:,3]],1)[:n+4800]
nf=1<<18; f=np.fft.rfftfreq(nf); w=1j*f*FS/688; c=w/(1+w); top=1-2*.106*(1-np.cos(2*np.pi*f)); F=np.fft.rfft(S,nf,axis=0); un=lambda X: resample_poly(np.fft.irfft(X,nf)[:n+4800],U,1)
own=[un(F[:,i]*top) for i in (0,1)]; cross=[un(F[:,1]*top*c),un(F[:,0]*top*c)]; t=np.arange(n)/FS; tri=lambda q:1-np.abs(2*(q%1)-1)
def dl(a,d): q=np.clip((np.arange(n)-d)*U,0,None); i=q.astype(int); u=q-i; return a[i]*(1-u)+a[i+1]*u
M=[]
for g in (0,336000,689760,1064640):
    D=[2.083*48*tri(2.0027*(t+g/FS)+.2134+x) for x in (0,.5)]; M.append(np.stack([S[:n,0]+dl(own[0],D[0])+dl(cross[0],D[1]),S[:n,1]+dl(own[1],D[1])+dl(cross[1],D[0])],1))
M=np.concatenate(M); s=butter(4,[60,18000],'bp',fs=FS,output='sos'); a,b=sosfiltfilt(s,M,axis=0),sosfiltfilt(s,p,axis=0); g=(a*b).sum()/(a*a).sum()
print('the plug-in against the model, 60 Hz-18 kHz, one level for everything: %.1f dB'%(10*np.log10(((b-g*a)**2).sum()/(b**2).sum())))
