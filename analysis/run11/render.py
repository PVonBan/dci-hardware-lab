import sys, os, subprocess, numpy as np, soundfile as sf
sys.path.insert(0,'/home/claude/dci-hardware-lab/analysis')
from lab10 import slotbank
T=os.environ.get('SSP550TEST','/home/claude/dci-effects/build/effects/SSP550/SSP550Test_artefacts/Release/SSP550Test')
L=os.environ.get('RUN11_LAB','/mnt/user-data/uploads/RSP-550/lab'); BK=L+'/RSP550-backup-20261018-041833.syx'
os.makedirs('ours',exist_ok=True)
slotbank(BK,'bankB.syx'); slotbank(BK,'bankA.syx',L+'/run11/tests11A.syx'); slotbank(BK,'bankC.syx',L+'/run11/tests11C.syx')
jobs={('B','labimp'):[35,36,37,70,71,72,73,74,76,78,81,86,87,88,100,1],('B','sweepm12'):[35,36,37,70,71,72,73,74,76,78,81,86,87,88,100],
 ('B','antiphase'):[70,100,76,73,35,86,87],('B','levser'):[70,58,50,35,1,87,86],('B','levserhf'):[1,58,50],('B','pnoise'):[70],
 ('B','musichi'):[87],('B','musiclo'):[87],('B','tonelv'):[87],('A','std'):list(range(118,125)),('C','tonelv'):[128],('C','musichi'):[128]}
for (b,k),ps in jobs.items():
    src=L+'/capture/stimulus.wav' if k=='std' else L+'/run11/stim/%s.wav'%k
    x,r=sf.read(src,always_2d=True,dtype='float32'); f=os.path.join('ours',k+'.f32'); x.tofile(f)
    od=os.path.join('ours',b+k); os.makedirs(od,exist_ok=True)
    subprocess.run([T,'--render',od,f,'bank%s.syx'%b]+[str(p) for p in ps],check=True,stdout=subprocess.DEVNULL)
    print(b,k,'done',flush=True)
