import numpy as np, os, subprocess
T='/home/claude/dci-effects/build/effects/SSP550/SSP550Test_artefacts/Release/SSP550Test'
def rend(b,k,p,env={}):
    od='ours/R_'+b+k; os.makedirs(od,exist_ok=True)
    subprocess.run([T,'--render',od,'ours/%s.f32'%k,'bank%s.syx'%b,str(p)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,env={**os.environ,**env})
    return np.fromfile('%s/%03d.f32'%(od,p),np.float32).reshape(-1,2).astype(float)
