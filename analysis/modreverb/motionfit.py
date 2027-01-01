# The plug-in's Motion (Motion.h) against the recorded moving reverb. Runs on the Mac that has the recordings:
#   python3 motionfit.py <lab capture folder>
# One still response S, out_L = a S_L + b d1(S_L) + c d2(S_R) (right: the mirror image). S comes from the recorded Depth-0 take M, which
# already holds the copies at their shortest delay: S = H^-1 M with H = a + (b, c) z^-d0, so the plug-in needs no filters of its own.
import sys,numpy as np,soundfile as sf
from scipy.signal import butter,sosfiltfilt,resample_poly
from scipy.optimize import minimize
L=sys.argv[1]; FS=48000; LAT=1133; G=np.array([10**(-4.1/20),10**(-4.6/20)]); N=int(1.3*FS); U=8
pos=[48000,384000,737760,1112640]; gap=(np.array(pos)-48000)/FS
def load(f): y,_=sf.read(L+'/'+f,always_2d=True); return y[LAT:]/G
m=load('run11/r4C-126-labimp.wav'); w=load('run10/r4A-116-labimp.wav'); N0=330000
bp=butter(4,[60,18000],'bp',fs=FS,output='sos'); mid=butter(4,[300,6000],'bp',fs=FS,output='sos')
tk=[m[p:p+N0] for p in pos]; lg=[10*np.log10((x[:24000,0]**2).sum()/(x[:24000,1]**2).sum()) for x in tk]; print('left level of the still repeats',np.round(lg,2))
M=np.mean([x*[10**((max(lg)-v)/20),1] for x,v in zip(tk,lg)],0)
W=[w[p:p+N0] for p in pos]; print('left/right of the moving ones',[round(10*np.log10((x[:24000,0]**2).sum()/(x[:24000,1]**2).sum()),2) for x in W])
Wf=[sosfiltfilt(bp,x,axis=0)[:N] for x in W]; Wm=[sosfiltfilt(mid,x,axis=0)[:N] for x in W]
nf=1<<19; om=np.fft.rfftfreq(nf); MF=np.fft.rfft(M,nf,axis=0)
def still(a,b,c,d0,eps=.02):
    z=np.exp(-2j*np.pi*om*d0); o=[]
    for sgn in (1,-1):
        H=a+(b+sgn*c)*z; X=(MF[:,0]+sgn*MF[:,1])/2; o.append(np.fft.irfft(X*np.conj(H)/(np.abs(H)**2+eps**2),nf)[:N0])
    return np.stack([o[0]+o[1],o[0]-o[1]],1)
tri=lambda p:1-np.abs(2*(p%1)-1)
t=np.arange(N)/FS
def moved(Su,f,ph,d0,dp):
    o=[]
    for c,x in enumerate((0,.5)):
        d=(d0+dp*48*tri(f*t+ph+x)); p=np.clip((np.arange(N)-d)*U,0,None); i=p.astype(int); u=p-i; o.append(Su[c][i]*(1-u)+Su[c][i+1]*u)
    return o
def up(S): return [resample_poly(S[:N+4800,c],U,1) for c in (0,1)]
A,B=int(.02*FS),int(1.2*FS)
def db(r,y): return 10*np.log10((r**2).sum(0)/(y**2).sum(0))
def null(q,sos,Y,ks=range(4),detail=False,S=None,step=1):
    a,b,c,d0,f,ph,dp=q; S0=still(a,b,c,d0) if S is None else S; Sf=sosfiltfilt(sos,S0[:N+9600],axis=0); Su=up(Sf); e=0; y2=0; o=[]
    for k in ks:
        d1,d2=moved(Su,f,(ph+f*gap[k])%1,d0,dp); P=np.stack([a*Sf[:N,0]+b*d1+c*d2,a*Sf[:N,1]+b*d2+c*d1],1)[A:B]; y=Y[k][A:B]
        s=(P*y).sum(0)/(P*P).sum(0); r=y-P*s; n=(y**2).sum(0); e+=((r**2).sum(0)/n).sum(); y2+=2; o.append((np.round(db(r,y),1).tolist(),np.round(20*np.log10(np.abs(s)),1).tolist()))
    return (10*np.log10(e/y2),o) if detail else 10*np.log10(e/y2)
base=dict(f=2.0027,ph=.2132,dp=2.083,d0=.0233*48)

from scipy.linalg import solve
f0,p0,dp0=2.0027,.2134,2.0825
def paths(Mx,k,taps,d0=.0233*48):
    Mu=[resample_poly(Mx[:,c],U,1) for c in (0,1)]; o=[]
    def dl(c,d): p=np.clip((np.arange(N)-d)*U,0,None); i=p.astype(int); u=p-i; return Mu[c][i]*(1-u)+Mu[c][i+1]*u
    D=[dp0*48*tri(f0*t+p0+f0*gap[k]+x) for x in (0,.5)]
    for c in (0,1):
        for l in taps: o.append(np.roll(Mx[:,c],l)[:N])
        for d in D:
            for l in taps: o.append(dl(c,d+l))
    return np.stack(o,1)[A:B]


# the structure found: still + own copy at the same level + the other side's copy through a first-order low cut; the recorder's right side is early by `skew` samples
def model(v,sos,Y,ks,det=False,eps=.02):
    o,x,fc,skew,b3=v; dS=dM=0; z=lambda d: np.exp(-2j*np.pi*om*d); w=1j*om*FS/(abs(fc)*1000); c=x*w/(1+w); ML,MR=MF[:,0],MF[:,1]*z(skew); T=[]
    for sg in (1,-1): h=1+(o+sg*c)*z(dS); T.append((ML+sg*MR)/2*np.conj(h)/(np.abs(h)**2+eps**2))
    SL,SR=T[0]+T[1],T[0]-T[1]; un=z(-skew); top=1-2*b3*(1-np.cos(2*np.pi*om))
    f2=lambda X: [resample_poly(sosfiltfilt(sos,np.fft.irfft(X,nf)[:N+4800]),U,1)]
    tL,tR=[sosfiltfilt(sos,np.fft.irfft(X,nf)[:N+4800]) for X in (SL,SR*un)]; oL,oR,xL,xR=[f2(X)[0] for X in (SL*top,SR*un*top,SR*c*top,SL*c*un*top)]; r=[]; lv=[]      # x?: what crosses into that side
    def dl(a,d): p=np.clip((np.arange(N)-d)*U,0,None); i=p.astype(int); u=p-i; return a[i]*(1-u)+a[i+1]*u
    for k in ks:
        D=[dp0*48*tri(f0*t+p0+f0*gap[k]+q) for q in (0,.5)]; P=np.stack([tL[:N]+o*dl(oL,D[0]+dM)+dl(xL,D[1]+dM),tR[:N]+o*dl(oR,D[1]+dM)+dl(xR,D[0]+dM)],1)[A:B]; y=Y[k][A:B]; q=(P*y).sum(0)/(P*P).sum(0); r.append(db(y-P*q,y)); lv.append(20*np.log10(np.abs(q)))
    r=np.array(r); return (np.round(r,1).tolist(),round(10*np.log10((10**(r/10)).mean()),2),np.round(lv,1).tolist()) if det else 10*np.log10((10**(r/10)).mean())

for st in ([1.,1.,.85,.5,0.],[1.,1.,.85,.5,.1],[1.,1.,.7,.5,.1]): print('start',st,model(st,bp,Wf,range(4),True)[1],flush=True)
st=[1.,1.,.75,.5,.1]
r=minimize(model,st,args=(bp,Wf,[0,1,3]),method='Nelder-Mead',options=dict(initial_simplex=np.vstack([st]+[np.array(st)+np.eye(5)[j]*d for j,d in enumerate((-.06,-.06,.15,.05,.03))]),maxiter=90,xatol=1e-3,fatol=3e-3)); print('fit on 1 2 4: own %.3f other %.3f low cut %.3f kHz skew %.3f top %.3f'%tuple(r.x)); print('held out 3rd',model(r.x,bp,Wf,[2],True))
g=lambda u: model([1.,1.,u[0],u[1],u[2]],bp,Wf,[0,1,3]); u0=r.x[2:]
q=minimize(g,u0,method='Nelder-Mead',options=dict(initial_simplex=np.vstack([u0]+[u0+np.eye(3)[j]*d for j,d in enumerate((.1,.03,.02))]),maxiter=45,xatol=1e-3,fatol=3e-3)).x; v=[1.,1.,*q]; print('levels exactly one: low cut %.3f kHz skew %.3f top %.3f'%tuple(q)); print('all',model(v,bp,Wf,range(4),True)); print('held out 3rd',model(v,bp,Wf,[2],True)[:2])
for lo,hi in ((60,250),(250,1000),(1000,4000),(4000,9000),(9000,16000)):
    s=butter(4,[lo,hi],'bp',fs=FS,output='sos'); print('  %d-%d'%(lo,hi),model(v,s,[sosfiltfilt(s,x,axis=0)[:N] for x in W],range(4),True)[1],flush=True)
