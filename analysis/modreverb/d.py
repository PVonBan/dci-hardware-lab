import io,contextlib
src=open('b.py').read().split('mx=2400')[0]
with contextlib.redirect_stdout(io.StringIO()): exec(src)
from scipy.optimize import minimize
from scipy.signal import resample_poly
U=8
def tri(ph): ph=ph%1; return 1-np.abs(2*ph-1)     # 0..1..0
def delayed(xu,d):   # xu = x upsampled U; d in samples (array)
    p=(np.arange(len(d))-d)*U; p=np.clip(p,0,len(xu)-3); i=p.astype(int); f=p-i; return xu[i]*(1-f)+xu[i+1]*f
def prep(Mx): return [resample_poly(Mx[:,c],U,1) for c in (0,1)]
def basis(Mx,Mu,f,ph,dmin,dp,skew,n):
    t=np.arange(n)/FS; a=tri(f*t+ph); b=tri(f*t+ph+.5+skew)
    return np.stack([Mx[:n,0],Mx[:n,1],delayed(Mu[0],(dmin+dp*a)*48),delayed(Mu[1],(dmin+dp*b)*48)],1)
def fit(Y,Mx,f0=2.0,dp0=2.0,a0=.02,b0=1.2,rate=(0.5,)):
    Mu=prep(Mx); a,b=int(a0*FS),int(b0*FS)
    def err(q,full=False):
        B=basis(Mx,Mu,*q,0,b)[a:b] if False else basis(Mx,Mu,q[0],q[1],q[2],q[3],0,b)[a:b]
        g,*_=np.linalg.lstsq(B,Y[a:b],rcond=None); r=Y[a:b]-B@g; e=10*np.log10((r**2).sum(0)/(Y[a:b]**2).sum(0)); 
        return (e,g,r) if full else 10*np.log10((r**2).sum()/(Y[a:b]**2).sum())
    best=min(((err((f0,p,0,dp0)),p) for p in np.arange(0,1,.004)))
    q=minimize(err,[f0,best[1],0,dp0],method='Nelder-Mead',options=dict(initial_simplex=[[f0,best[1],0,dp0],[f0+.01,best[1],0,dp0],[f0,best[1]+.004,0,dp0],[f0,best[1],.02,dp0],[f0,best[1],0,dp0+.03]],xatol=1e-6,fatol=1e-4,maxiter=800)).x
    return q,err(q),*err(q,True)
if __name__=='__main__':
    for k in range(4):
        q,e,ee,g,r=fit(W[k],M)
        print('imp %d: null %.1f dB (L %.1f R %.1f)  rate %.4f Hz phase %.4f dmin %.4f depth %.4f ms'%(k+1,e,*ee,*q)); print('   gains (rows staticL staticR movL movR; cols outL outR)',np.round(g,3).tolist())
