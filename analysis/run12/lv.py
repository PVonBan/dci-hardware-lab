import numpy as np, sys
from common import *
from rend import rend
S=[s for s in SEG['levser']['segments'] if s[0]!='burst']
def gains(y):
    return np.array([db(rms(y[p0+12000:p0+108000])).mean()+int(s[3:]) for s,p0,n in S])
def burst(y):
    s,p0,n=[x for x in SEG['levser']['segments'] if x[0]=='burst'][0]
    e=db(np.sqrt(np.convolve(y[p0:p0+5*48000].mean(1)**2,np.ones(480)/480,'same')))
    t=lambda ms: e[int((3+ms/1000)*48000)]  # after the burst ends at 3 s
    return [e[int(2.5*48000)]-e[int(1.5*48000)], t(10)-e[int(4.5*48000)], t(50)-e[int(4.5*48000)], t(100)-e[int(4.5*48000)], t(300)-e[int(4.5*48000)]]
if __name__=='__main__':
    env=dict(kv.split('=') for kv in (sys.argv[2] if len(sys.argv)>2 else '').split(',') if kv)
    for p in [int(x) for x in sys.argv[1].split(',')]:
        u=unit('r4A-%03d-levser.wav'%p); o=rend('A','levser',p,env)
        gu,go=gains(u),gains(o)
        print(p,'unit',' '.join('%5.1f'%x for x in gu[::2]),'| ours',' '.join('%5.1f'%x for x in go[::2]))
        print('    burst: rise, after 10/50/100/300 ms vs settled: unit',' '.join('%.1f'%x for x in burst(u)),'| ours',' '.join('%.1f'%x for x in burst(o)))
