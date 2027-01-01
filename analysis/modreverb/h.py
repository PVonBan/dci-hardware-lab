from g import *
f=2.0027; gaps=np.array([0,336000,336000+353760,336000+353760+374880,0,0])/48000; gaps[4]=(1507680-48000)/48000; gaps[5]=(1843680-48000)/48000
Mu=prep(M)
# one global fit: rate, phase0, dmin, depth; phases of all impulses follow from time
def Bk(q,k,tp,hi=b): return paths(M,Mu,q[0],(q[1]+q[0]*gaps[k])%1,q[2],q[3],hi,tp)[a:hi]
def glob(q,tp=list(range(-3,4)),rep=False):
    t=0;y=0
    for k in range(4):
        B=Bk(q,k,tp)[::2]; Y=W[k][a:b][::2]; r=Y-B@lsq(B,Y,1e-5); t+=(r**2).sum(); y+=(Y**2).sum()
    return 10*np.log10(t/y)
c=min((glob((r,.2132,.0233,2.083)),r) for r in np.arange(1.9990,2.0065,.0005)); print('coarse',c)
x0=[c[1],.2132,.0233,2.083]; S=[x0]+[[v+(d if i==j else 0) for j,v in enumerate(x0)] for i,d in enumerate((.0002,.003,.003,.003))]
q=minimize(glob,x0,method='Nelder-Mead',options=dict(initial_simplex=S,xatol=1e-6,fatol=1e-3,maxiter=80)).x; print('global rate %.5f phase %.4f dmin %.4f depth %.4f'%tuple(q),'null',glob(q))
for nt in (1,4,8,16,24):
    taps=list(range(-nt,nt+1)); Bs=[Bk(q,k,taps) for k in range(4)]; out=[]
    for h in range(4):
        tr=[k for k in range(4) if k!=h]; A=0;Y=0
        for k in tr: w=1/np.sqrt((W[k][a:b]**2).mean(0)); A=A+Bs[k].T@Bs[k]; Y=Y+Bs[k].T@(W[k][a:b]*w)
        A[np.diag_indices_from(A)]+=1e-5*np.trace(A)/len(A); g=solve(A,Y,assume_a='pos'); y=W[h][a:b]; p=Bs[h]@g; s=(p*y).sum(0)/(p*p).sum(0); out.append(dbn(y-p*s,y).tolist())
    print('taps',nt,'held-out null',out,flush=True)
np.save('q.npy',q)
# what would crossfading static snapshots do: predict impulse 4 from a mix of 1-3; and the plain static
y=W[3][a:b]; X=np.stack([W[k][a:b] for k in range(3)],0)
for c2 in (0,1): A=X[:,:,c2].T; g=np.linalg.lstsq(A,y[:,c2],rcond=None)[0]; print('best mix of 3 snapshots -> 4th, ch',c2,dbn(y[:,c2:c2+1]-(A@g)[:,None],y[:,c2:c2+1]))
