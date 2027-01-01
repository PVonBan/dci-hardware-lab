import io,contextlib,numpy as np,soundfile as sf
src=open('b.py').read().split('# program params')[0]; exec(src)
rng=np.random.default_rng(7); N0=330000
edges=[0,90,180,355,710,1400,2800,5600,11200,24000]
def split(x):
    n=len(x); nf=1<<int(np.ceil(np.log2(2*n))); X=np.fft.rfft(x,nf,axis=0); f=np.fft.rfftfreq(nf,1/FS); o=[]
    def low(c): return np.zeros_like(f) if c<=0 else (np.ones_like(f) if c>=24000 else .5*(1-np.tanh(4*np.log2(np.maximum(f,1)/c))))
    for a,b in zip(edges[:-1],edges[1:]): o.append(np.fft.irfft(X*(low(b)-low(a))[:,None],nf,axis=0)[:n])
    return o
def env(x,h=1200): n=len(x)//h; return 10*np.log10((x[:n*h]**2).reshape(n,h,-1).mean((1,2))+1e-20)
def clean(irs,rep='',ref=None):
    """irs: list of repeats (n,2). average, then per band: fitted decay, tail below the noise replaced by shaped noise"""
    x=np.mean(irs,0); x=x-x[-60000:].mean(0); out=np.zeros((int(9*FS),2)); info=[]
    for bi,b in enumerate(split(x)):
        e=env(b); t=(np.arange(len(e))+.5)*1200/FS; nz=np.median(e[-50:]); pk=np.argmax(e[:20]); lim=np.nonzero(e[pk:]<nz+9)[0]; j=pk+(lim[0] if len(lim) else len(e)-1)
        if e[100:].max()>e[pk]-12: j=pk+8      # a rumble in the recording, later and nearly as loud as the reverb: rebuild from 0.2 s on
        lo=pk+max(2,int((j-pk)*.35)); 
        if j-lo<4: 
            xo=max(t[j],.06); sl=-60/.5; lv=e[pk]-20
        else:
            p=np.polyfit(t[lo:j],e[lo:j],1); sl=min(p[0],-6); xo=t[j-1]; lv=np.polyval(p,xo)
        if ref is not None:      # slopes from the average of the four mono repeats; the level where the two meet from this take
            sl=ref[bi]; j2=max(pk+3,j); xo=t[min(j2,len(t))-1]; w_=slice(max(pk+1,j2-8),j2); lv=np.mean(e[w_]-sl*(t[w_]-xo))
        T=np.arange(len(out))/FS; fade=np.clip((T-(xo-.05))/.1,0,1); A=np.cos(fade*np.pi/2); Bf=np.sin(fade*np.pi/2)
        L2=min(len(b),len(out)); s=np.zeros_like(out); s[:L2]=b[:L2]*A[:L2,None]
        seg_=b[int(max(.02,xo-.3)*FS):int(xo*FS)]; C=np.cov(seg_.T)+1e-20*np.eye(2); C/=np.trace(C)/2; ch=np.linalg.cholesky(C)
        nn=split(rng.standard_normal((len(out),2)))[bi]; nn/=nn.std(); nn=nn@ch.T; s+=nn*(10**((lv+sl*(T-xo))/20)*Bf)[:,None]
        out+=s; info.append((round(-60/sl,2),round(e[pk]-nz)))
    return out,info
def take(f): y=load(f); return [y[p:p+N0] for n,p,c in seg]
if __name__=='__main__':
    names={'Large Hall 1':109,'Warm Plate':110,'Large Hall 2':111,'Medium Hall 2':112,'Large Room':113,'Small Room':114,'Bright Plate':115,'Heaven (still)':None}; D={}
    for nm,a in names.items():
        s=take('run11/r4C-126-labimp.wav' if a is None else 'run10/r4A-%d-labimp.wav'%a)
        r=s[:4]; nul=[10*np.log10(((r[i][:24000,1]-r[0][:24000,1])**2).sum()/(r[0][:24000,1]**2).sum()) for i in (1,2,3)]
        lg=[10*np.log10((x[:24000,0]**2).sum()/(x[:24000,1]**2).sum()) for x in r]
        fac=[10**((max(lg)-v)/20) for v in lg]; r=[x*[k,1] for x,k in zip(r,fac)]
        LR=(s[4]-s[5])[:24000]; ts=10*np.log10((LR**2).sum()/((s[4][:24000]**2).sum()+(s[5][:24000]**2).sum()))
        c,info=clean(r); D[nm]=c
        print('%-15s repeats match %s dB | left sag %s | L in vs R in differ %.1f dB | RT60 / range per band 63..16k: %s'%(nm,np.round(nul,0),np.round(np.array(lg)-max(lg),1),ts,' '.join('%s/%d'%i for i in info)))
    np.savez('irs.npz',**{k.replace(' ','_').replace('(','').replace(')',''):v.astype(np.float32) for k,v in D.items()})
