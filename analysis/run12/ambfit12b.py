from ambfit12 import *
x1=np.array([21.0,130,0.87,5.1,3000,0.4,0.2,0.28])
bnd=[(0,40),(60,300),(0.1,3),(-6,12),(1500,8000),(0.15,1.5),(0,1),(0.02,1.5)]
d,g,b=ev(x1); print('start tf %.2f tone %s burst %s'%(np.sqrt(np.mean(d**2)),' '.join('%.1f'%x for x in g),b))
r=minimize(cost,x1,method='Powell',bounds=bnd,options={'maxfev':200,'xtol':0.02,'ftol':1e-3})
