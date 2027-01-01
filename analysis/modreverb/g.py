import sys, numpy as np
import d as D
from d import *
from scipy.linalg import solve
def paths(Mx,Mu,f,ph,dmin,dp,n,taps):
    t=np.arange(n)/FS; d1=(dmin+dp*tri(f*t+ph))*48; d2=(dmin+dp*tri(f*t+ph+.5))*48; o=[]
    for c in (0,1):
        for l in taps: o.append(np.roll(Mx[:,c],l)[:n])
        for d in (d1,d2):
            for l in taps: o.append(delayed(Mu[c],d+l))
    return np.stack(o,1)
def lsq(B,Y,ridge=1e-4): A=B.T@B; A[np.diag_indices_from(A)]+=ridge*np.trace(A)/len(A); return solve(A,B.T@Y,assume_a='pos')
a,b=int(.02*FS),int(1.2*FS)
def dbn(r,y): return np.round(10*np.log10((r**2).sum(0)/(y**2).sum(0)),1)
def run(W,M,taps,ridge,verbose=True,f0=2.0,dp0=2.07):
    Mu=prep(M); Q=[]
    def nul(q,k,tp): B=paths(M,Mu,q[0],q[1],q[2],q[3],b,tp)[a:b]; g=lsq(B,W[k][a:b],ridge); r=W[k][a:b]-B@g; return 10*np.log10((r**2).sum()/(W[k][a:b]**2).sum())
    for k in range(4):
        tp=range(-1,2); p=min((nul((f0,p,0,dp0),k,[0]),p) for p in np.arange(0,1,.01))[1]
        q=minimize(nul,[f0,p,0,dp0],args=(k,tp),method='Nelder-Mead',options=dict(initial_simplex=[[f0,p,0,dp0],[f0+.01,p,0,dp0],[f0,p+.006,0,dp0],[f0,p,.02,dp0],[f0,p,0,dp0+.03]],xatol=1e-5,fatol=1e-3,maxiter=200)).x
        Q.append(q)
        if verbose: print('imp',k+1,'rate %.4f phase %.4f dmin %.4f depth %.4f'%tuple(q),'null',round(nul(q,k,taps),1))
    return Mu,Q
if __name__=='__main__':
    Mu,Q=run(W,M,list(range(-8,9)),1e-5)
    f=np.mean([q[0] for q in Q]); dm=np.mean([q[2] for q in Q]); dp=np.mean([q[3] for q in Q]); print('common',f,dm,dp)
    for nt in (1,2,4,8,16,24):
        taps=list(range(-nt,nt+1)); out=[]
        Bs=[paths(M,Mu,*Q[k],b,taps)[a:b] for k in range(4)]
        for h in range(4):
            tr=[k for k in range(4) if k!=h]
            A=np.concatenate([Bs[k] for k in tr]); Y=np.concatenate([W[k][a:b] for k in tr]); g=lsq(A,Y,1e-5); y=W[h][a:b]; p=Bs[h]@g
            s=(p*y).sum(0)/(p*p).sum(0); out.append(dbn(y-p*s,y))
        print('taps +-%d held-out null dB (L,R per impulse, level-matched):'%nt,[list(x) for x in out],flush=True)
