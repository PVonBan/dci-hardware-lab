import numpy as np
FS=48000
def mag(b,a,f):
    z=np.exp(-2j*np.pi*f/FS); return 20*np.log10(np.abs((b[0]+b[1]*z+b[2]*z*z)/(a[0]+a[1]*z+a[2]*z*z)))
def shelf(f0,g,Q,high):
    A=10**(g/40); w=2*np.pi*f0/FS; al=np.sin(w)/(2*Q); c=np.cos(w); s=2*np.sqrt(A)*al
    if high:
        b=[A*((A+1)+(A-1)*c+s),-2*A*((A-1)+(A+1)*c),A*((A+1)+(A-1)*c-s)]; a=[(A+1)-(A-1)*c+s,2*((A-1)-(A+1)*c),(A+1)-(A-1)*c-s]
    else:
        b=[A*((A+1)-(A-1)*c+s),2*A*((A-1)-(A+1)*c),A*((A+1)-(A-1)*c-s)]; a=[(A+1)+(A-1)*c+s,-2*((A-1)+(A+1)*c),(A+1)+(A-1)*c-s]
    return b,a
def peak(f0,g,Q):
    A=10**(g/40); w=2*np.pi*f0/FS; al=np.sin(w)/(2*Q); c=np.cos(w)
    return [1+al*A,-2*c,1-al*A],[1+al/A,-2*c,1-al/A]
