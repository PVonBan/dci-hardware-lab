import numpy as np, soundfile as sf
from scipy.signal import butter, sosfiltfilt, fftconvolve
L='/tmp/mr/lab/'; FS=48000; LAT=1133; G=np.array([10**(-4.1/20),10**(-4.6/20)])
seg=[l.split() for l in open('labimp.txt')]; seg=[(a,int(b),int(c)) for a,b,c in seg]
def load(f): y,_=sf.read(L+'capture/'+f,always_2d=True); return y[LAT:]/G
# program params
d=open(L+'RSP550-backup-20261018-041833.syx','rb').read(); P={}; i=0
while i<len(d)-105:
    if d[i]==0xF0 and d[i+1]==0x41 and d[i+4]==0x12 and d[i+105]==0xF7 and d[i+5] in(3,4): n=d[i+6]+1 if d[i+5]==3 else d[i+6]+129; P[n]=d[i+8:i+104]; i+=106
    else: i+=1
for n in (33,34):
    print(n,P[n][:16],'alg',P[n][0x11])
    for l in open('/home/claude/dci-hardware-lab/devices/rsp550/fields.tsv'):
        a,off,w,mn,mx,nm,full,vals=l.rstrip('\n').split('\t')
        if a=='36':
            off=int(off); v=[float(x) for x in vals.split(',')]; r=P[n][off]|(P[n][off+1]<<7) if w=='2' else P[n][off]; print('  ',nm,v[r-int(mn)] if r-int(mn)<len(v) else r,end=';')
    print()
so=butter(4,[300,6000],'bp',fs=FS,output='sos')
m=load('run11/r4C-126-labimp.wav'); M=np.mean([m[p:p+330000] for n,p,c in seg[:4]],0); M=sosfiltfilt(so,M,axis=0)
w=load('run10/r4A-116-labimp.wav')
W=[sosfiltfilt(so,w[p:p+c][:330000],axis=0) for n,p,c in seg]
def xc(x,ref,a,n,mx):
    s=x[a:a+n]; r=ref[a-mx:a+n+mx]; c=fftconvolve(r,s[::-1],'valid'); e=np.sqrt(np.convolve(r**2,np.ones(n),'valid')*(s**2).sum()); return c/e
mx=2400
for ch in (0,1):
  for k in range(4):
    print('ch',ch,'imp',k+1)
    for t in (.06,.1,.2,.3,.5,.8,1.2,1.6):
        a=int(t*FS); c=xc(W[k][:,ch],M[:,ch],max(a,mx),2400,mx); o=[]; cc=np.abs(c).copy()
        for _ in range(4): j=cc.argmax(); o.append('%+.2fms %.2f'%((j-mx)/48.,c[j])); cc[max(0,j-12):j+12]=0
        print('   t=%.2f'%t,' | '.join(o))
