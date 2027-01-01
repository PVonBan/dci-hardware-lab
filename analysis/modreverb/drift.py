# Drifting Hall for the plug-in's Motion: the Depth-0 recording with the copies taken out of it.
#   python3 drift.py <in.flac> <out.flac>
# A take at Mod Depth 0 is not a still reverb: it already holds each side's copy and the other side's crossed one, at no delay. With
# S the reverb inside, left = 2 S_L + c S_R, right = 2 S_R + c S_L, c = a first-order low cut at 688 Hz (motionfit.py). The
# recorder's right side is 0.488 samples early. This solves for S, for each input.
import sys,numpy as np,soundfile as sf
x,fs=sf.read(sys.argv[1],always_2d=True); n=len(x); nf=1<<int(np.ceil(np.log2(n+fs))); f=np.fft.rfftfreq(nf); z=np.exp(-2j*np.pi*f)
k=1-np.exp(-2*np.pi*688/fs); c=1-k/(1-(1-k)*z); o=np.zeros_like(x)
for i in (0,2):
    L,R=np.fft.rfft(x[:,i],nf),np.fft.rfft(x[:,i+1],nf)*np.exp(-2j*np.pi*f*.488); M,D=(L+R)/(2+c),(L-R)/(2-c)
    for j,X in ((0,(M+D)/2),(1,(M-D)/2)): o[:,i+j]=np.fft.irfft(X,nf)[:n]
o[-480:]*=np.linspace(1,0,480)[:,None]; o*=.9/np.abs(o).max(); sf.write(sys.argv[2],o,fs,subtype='PCM_24')
print('energy per path, dB:',np.round(10*np.log10((o**2).sum(0)/(x**2).sum(0)),1))
