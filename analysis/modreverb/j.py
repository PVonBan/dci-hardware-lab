from g import *
import h_q as HQ
m=load('run11/r4C-126-labimp.wav'); w=load('run10/r4A-116-labimp.wav'); N0=330000; q=np.load('q.npy')
bp=butter(4,[60,18000],'bp',fs=FS,output='sos'); fl=lambda x:sosfiltfilt(bp,x,axis=0)
Mf=fl(np.stack([m[p:p+N0] for n,p,c in seg[:4]]).mean(0)); Wf=[fl(w[p:p+N0]) for n,p,c in seg[:4]]; Mu=prep(Mf); gaps=HQ.gaps
taps=list(range(-24,25)); hi=int(1.0*FS); a=int(.02*FS)
Bs=[paths(Mf,Mu,q[0],(q[1]+q[0]*gaps[k])%1,q[2],q[3],hi,taps)[a:hi] for k in range(4)]
def solve_(ks):
    A=0;Y=0
    for k in ks: w_=1/np.sqrt((Wf[k][a:hi]**2).mean(0)); A=A+Bs[k].T@Bs[k]; Y=Y+Bs[k].T@(Wf[k][a:hi]*w_)
    A[np.diag_indices_from(A)]+=1e-5*np.trace(A)/len(A); return solve(A,Y,assume_a='pos')
g=solve_([0,1,2]); y=Wf[3][a:hi]; p=Bs[3]@g; s=(p*y).sum(0)/(p*p).sum(0); print('full band held-out null',dbn(y-p*s,y))
for lo,h2 in ((60,125),(125,250),(250,500),(500,1000),(1000,2000),(2000,4000),(4000,8000),(8000,16000)):
    so=butter(4,[lo,h2],'bp',fs=FS,output='sos'); print('  %d-%d'%(lo,h2),dbn(sosfiltfilt(so,y-p*s,axis=0),sosfiltfilt(so,y,axis=0)))
g=solve_([0,1,2,3])
# undo the per-channel normalisation: level of run-10 wet takes, right channel as reference for both (the left return sagged)
lev=np.sqrt(np.median([(Wf[k][a:hi]**2).mean(0) for k in range(4)],0)); g=g*lev; np.savez('model.npz',g=g,taps=taps,q=q,M=Mf)
# what is the structure: overall gain of each path at 1 kHz
e=np.exp(-2j*np.pi*1000/FS*np.array(taps)); n=len(taps)
for i,nm in enumerate(('L still','L d1','L d2','R still','R d1','R d2')): print(nm,np.round(np.abs(e@g[i*n:(i+1)*n]),3))
# pink: held-out signal, other programme (direct sound on)
lm,_=sf.read(L+'run10/stim/labmisc.wav',always_2d=True); cap=load('run10/r4B-033-labmisc.wav')
def motion(C,f,ph,dmin,dp):
    return paths(C,prep(C),f,ph,dmin,dp,len(C),taps)@g
for nm,p0,c in (('pink',1608000,384000),('longtones',504000,672000)):
    x=fl(lm[p0:p0+c]); y=fl(cap[p0:p0+c]); C=np.stack([fftconvolve(x[:,0],Mf[:,k]/.5)[:c] for k in (0,1)],1)
    act=slice(4000,min(c,300000)); X=np.stack([np.roll(x[:,0],l) for l in range(-12,13)],1)
    def nul(ph,full=False):
        v=motion(C[:act.stop],q[0],ph,q[2],q[3]); o=[]
        for k in (0,1):
            A=np.concatenate([X[act],v[act,k:k+1]],1); gg=np.linalg.lstsq(A,y[act,k],rcond=None)[0]; r=y[act,k]-A@gg; wet=y[act,k]-X[act]@gg[:-1]; o.append(10*np.log10((r**2).sum()/(wet**2).sum()))
        return o
    best=min((sum(nul(ph)),ph) for ph in np.arange(0,1,.05)); best=min((sum(nul(ph)),ph) for ph in best[1]+np.arange(-.05,.05,.01)); best=min((sum(nul(ph)),ph) for ph in best[1]+np.arange(-.01,.01,.002))
    print(nm,'phase %.3f'%(best[1]%1),'left over, relative to the reverb alone (L,R dB)',np.round(nul(best[1]),1),flush=True)
