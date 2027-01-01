# the eight responses as true-stereo files: L->L, L->R, R->L, R->R; 48 kHz, 24-bit FLAC
from k import *
import os
names=[('Long Hall',109),('Deep Hall',111),('Middle Hall',112),('Wide Room',113),('Tight Room',114),('Dark Plate',110),('Clear Plate',115),('Drifting Hall',None)]
os.makedirs('resp',exist_ok=True); tot=0
for nm,a in names:
    s=take('run11/r4C-126-labimp.wav' if a is None else 'run10/r4A-%d-labimp.wav'%a); n=48000
    lg=[10*np.log10((x[:24000,0]**2).sum()/(x[:24000,1]**2).sum()) for x in s[:4]]; m=s[int(np.argmax(lg))]      # the repeat whose left return did not sag
    IL,IR=s[4],s[5]; G2=np.ones((2,2))
    for c in (0,1): G2[c]=np.linalg.lstsq(np.stack([IL[:n,c],IR[:n,c]],1),m[:n,c],rcond=None)[0]
    IL=IL*G2[:,0]; IR=IR*G2[:,1]; nul=10*np.log10(((IL+IR-m)[:n]**2).sum(0)/(m[:n]**2).sum(0))
    fac=[10**((max(lg)-v)/20) for v in lg]; _,inf=clean([x*[k,1] for x,k in zip(s[:4],fac)]); rt=[v[0] for v in inf]
    for b_ in range(7,-1,-1):      # a band with under 30 dB of decay above the noise follows its upper neighbour
        if inf[b_][1]<30: rt[b_]=min(rt[b_],rt[b_+1]*1.15)
    ref=[-60/v for v in rt]; A,i1=clean([IL],ref=ref); B,i2=clean([IR],ref=ref); X=np.concatenate([A,B],1)
    sm=A+B; chk=10*np.log10(((sm[:12000]-m[:12000])**2).sum(0)/(m[:12000]**2).sum(0))
    st=int(np.argmax(np.abs(X).max(1)>.002*np.abs(X).max())); st=max(0,st-48); X=X[st:]
    e=10*np.log10((X[:len(X)//480*480]**2).reshape(-1,480,4).mean((1,2))+1e-20); end=(np.nonzero(e>e.max()-96)[0][-1]+1)*480; end=min(end,len(X)); X=X[:end]; X[-4800:]*=np.linspace(1,0,4800)[:,None]
    jump=np.abs(np.diff(e[:end//480])).max() if 0 else 0
    X*=.9/np.abs(X).max(); f='resp/%s.flac'%nm; sf.write(f,X,FS,subtype='PCM_24'); sz=os.path.getsize(f)/1e6; tot+=sz
    print(rt); print('%-13s %.2f s, start cut %.1f ms, left gain fixes %s dB, L+R against the mono take %s dB, kept through the clean-up %s dB, %.1f MB'%(nm,len(X)/FS,st/48,np.round(20*np.log10(G2[0]),1),np.round(nul,0),np.round(chk,0),sz))
print('total %.1f MB'%tot)
