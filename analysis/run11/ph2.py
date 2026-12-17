import numpy as np, sys
from scipy.signal import medfilt
from ph import env
from common import *
for f in sys.argv[1:]:
    y=unit(f) if f.startswith('r4') else np.fromfile(f,np.float32).reshape(-1,2).astype(float)
    d=env(y)[200:1400]; d=d-medfilt(d,151); d=np.clip(d,-20,20)
    w=np.hanning(len(d)); S=np.abs(np.fft.rfft((d-d.mean())*w,8192)); fr=np.fft.rfftfreq(8192,0.01)
    m=(fr>0.15)&(fr<12); fr=fr[m]; S=S[m]; o=np.argsort(S)[::-1]
    pk=[];
    for i in o:
        if all(abs(fr[i]-q)>0.12 for q in pk): pk.append(fr[i])
        if len(pk)==4: break
    print(f, ' '.join('%.2f'%q for q in pk))
