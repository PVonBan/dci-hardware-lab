import numpy as np, os, subprocess, sys
from scipy.signal import welch
from common import *
T='/home/claude/dci-effects/build/effects/SSP550/SSP550Test_artefacts/Release/SSP550Test'
c=np.array([63,125,250,500,1000,2000,4000,8000,12500.])
def bands(y):
    f,P=welch(y[:734400],FS,nperseg=8192,axis=0); P=P.mean(1)
    return np.array([10*np.log10(P[(f>=x/np.sqrt(2))&(f<x*np.sqrt(2))].mean()) for x in c])
def rend(b,k,p,env):
    od='ours/R_'+b+k; os.makedirs(od,exist_ok=True)
    subprocess.run([T,'--render',od,'ours/%s.f32'%k,'bank%s.syx'%b,str(p)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,env={**os.environ,**env})
    return np.fromfile('%s/%03d.f32'%(od,p),np.float32).reshape(-1,2).astype(float)
u1,u2=bands(unit('r4B-087-musichi.wav')),bands(unit('r4C-128-musichi.wav'))
if __name__=='__main__': print('unit fast-slow', ' '.join('%5.1f'%v for v in u2-u1))
if __name__=='__main__': print('unit slow abs ', ' '.join('%5.1f'%v for v in u1))
for spec in ([] if __name__!="__main__" else (sys.argv[1:] or [""])):
    env=dict(kv.split('=') for kv in spec.split(',') if kv)
    o1,o2=bands(rend('B','musichi',87,env)),bands(rend('C','musichi',128,env))
    print('%-20s f-s'%spec, ' '.join('%5.1f'%v for v in o2-o1),' | slow u-o',' '.join('%5.1f'%v for v in u1-o1),' | fast u-o',' '.join('%5.1f'%v for v in u2-o2))
