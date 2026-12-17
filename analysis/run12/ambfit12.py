import numpy as np, sys, os
sys.path.insert(0,'/home/claude/r12')
from scipy.optimize import minimize
import common as C12
from lv import gains, burst
from rend import rend as rend12
import tf as TFA
# run 11 A118 (std, effect only, EQ flat)
import soundfile as sf
def u11(f):
    y,_=sf.read('/mnt/user-data/uploads/lab/capture/run11/'+f,always_2d=True); y=y[1133:]; return y/C12.G
C3=1000*2**(np.arange(-15,15)/3); m=(C3>=80)&(C3<=16000)
def third(y): return np.mean([TFA.third(*TFA.tf(y,c))[1] for c in (0,1)],0)
U118=third(u11('r4A-118-std.wav'))
import subprocess
T='/home/claude/dci-effects/build/effects/SSP550/SSP550Test_artefacts/Release/SSP550Test'
def rend11(env):
    od='ours/R11_A118'; os.makedirs(od,exist_ok=True)
    subprocess.run([T,'--render',od,'ours/std.f32','/home/claude/r11/bankA.syx','118'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,env={**os.environ,**env})
    return np.fromfile(od+'/118.f32',np.float32).reshape(-1,2).astype(float)
u113=C12.unit('r4A-113-levser.wav'); G113=gains(u113); B113=np.array(burst(u113))
names=['T_ASH','T_AF','T_AW','T_AHS','T_AHF','T_ART','T_AER','T_ATAIL']
x0=np.array([30.5,100.6,0.482,6.36,3369,2.0,0.207,0.254])
best=[1e9]
def ev(v):
    env={k:'%.4f'%x for k,x in zip(names,v)}; env.update({'T_ADH':'48000','T_ADR':'1'})
    o=rend11(env); d=(U118-third(o))[m]
    o2=rend12('A','levser',113,env); g=G113-gains(o2); b=B113[1:4]-np.array(burst(o2))[1:4]
    return d,g,b
def cost(v):
    d,g,b=ev(v); c=np.mean(d**2)+np.mean(g**2)+0.3*np.mean(b**2)
    if c<best[0]: best[0]=c; print('%.2f tf %.2f tone %.2f burst %s'%(c,np.sqrt(np.mean(d**2)),np.sqrt(np.mean(g**2)),' '.join('%.1f'%x for x in b)),' '.join('%s=%.3f'%(k,x) for k,x in zip(names,v)),flush=True)
    return c
if __name__=='__main__':
    d,g,b=ev(x0); print('start tf %.2f tone %s burst %s'%(np.sqrt(np.mean(d**2)),' '.join('%.1f'%x for x in g),b))
    r=minimize(cost,x0*np.array([1,1,1,1,1,0.25,1,1]),method='Powell',options={'maxfev':200,'xtol':0.02,'ftol':1e-3})
