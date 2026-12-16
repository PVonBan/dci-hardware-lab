import os
import numpy as np, soundfile as sf, json, os
L=os.environ.get('RUN11_LAB','/mnt/user-data/uploads/RSP-550/lab'); C=L+'/capture/run11'; FS=48000
SEG=json.load(open(L+'/run11/stim/segments.json'))
LAT=1133; G=np.array([10**(-4.1/20),10**(-4.6/20)])
def unit(f, lat=LAT, gain=True):
    y,_=sf.read(os.path.join(C,f),always_2d=True)
    y=y[lat:]; return y/G if gain else y
def ours(b,k,p):
    return np.fromfile('ours/%s%s/%03d.f32'%(b,k,p),np.float32).reshape(-1,2).astype(float)
def seg(k,name):
    for s,p0,n in SEG[k]['segments']:
        if s==name: return p0,n
def db(x): return 20*np.log10(np.maximum(x,1e-12))
def rms(x): return np.sqrt(np.mean(x**2,0))
