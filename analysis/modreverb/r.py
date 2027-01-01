from k import *
from g import delayed,prep,tri,paths
import subprocess,base64,json
Z=np.load('irs.npz'); m=np.load('model.npz'); q=m['q']; g=m['g']; taps=list(m['taps'])
x,_=sf.read(L+'run11/stim/musichi.wav',always_2d=True); x=x[:int(15.3*FS)]; fo=np.ones(len(x)); fo[-2400:]=np.linspace(1,0,2400); x=x*fo[:,None]
mono=x.mean(1); n=len(x)+int(4*FS); dry=np.zeros((n,2)); dry[:len(x)]=x
def conv(ir): return np.stack([fftconvolve(mono,ir[:,c]/.5)[:n] for c in (0,1)],1)
def heaven_motion(C): return paths(C,prep(C),q[0],.2,q[2],q[3],len(C),taps)@g
def motion(C,f=2.0027,depth=2.083):
    u=prep(C); t=np.arange(len(C))/FS; a=delayed(u[0],depth*48*tri(f*t)); b=delayed(u[1],depth*48*tri(f*t+.5)); return np.stack([.5*C[:,0]+.43*a+.21*b,.5*C[:,1]+.43*b+.21*a],1)
def rms(v): return np.sqrt((v[:len(x)]**2).mean())
H=conv(Z['Heaven_still']); LH=conv(Z['Large_Hall_1']); out={}
for nm,w in (('Heaven still',H),('Heaven moving',heaven_motion(H)),('Large Hall 1 still',LH),('Large Hall 1 moving',motion(LH))):
    w=w/rms(w)*rms(dry); out[nm]=.75*dry+.5*w; out[nm+' wet']=w
# real against rebuilt: wet-only impulse 4, never used in that fit
w=load('run10/r4A-116-labimp.wav'); k=3; p0=seg[k][1]; real=w[p0:p0+int(3*FS)]; gaps=[0,336000,689760,1064640]
Mm=np.mean(take('run11/r4C-126-labimp.wav')[:4],0); reb=(paths(Mm,prep(Mm),q[0],(q[1]+q[0]*gaps[k]/48000)%1,q[2],q[3],int(3*FS),taps)@g)
s=(real[:48000]*reb[:48000]).sum(0)/(reb[:48000]**2).sum(0); print('scale',s); real=real/s; print('unfiltered null',10*np.log10(((real-reb)[1000:48000]**2).sum(0)/(real[1000:48000]**2).sum(0)))
out['Unit: recorded']=real; out['Unit: rebuilt']=reb; out['Unit: normal reverb, still']=Mm[:int(3*FS)]
pk=max(np.abs(v).max() for a,v in out.items() if not a.startswith('Unit')); pu=max(np.abs(v).max() for a,v in out.items() if a.startswith('Unit'))
J={}
for a,v in out.items():
    v=v*.89/(pu if a.startswith('Unit') else pk); f='out_'+a.replace(' ','_').replace(':','').replace(',','')+'.wav'; sf.write(f,v,FS,subtype='PCM_24'); subprocess.run(['ffmpeg','-loglevel','error','-y','-i',f,'-b:a','192k',f[:-4]+'.mp3'],check=True); J[a]=base64.b64encode(open(f[:-4]+'.mp3','rb').read()).decode(); print(a,round(20*np.log10(rms(v)),1))
json.dump(J,open('a.json','w'))
