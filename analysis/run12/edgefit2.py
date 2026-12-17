from edgefit import *
import edgefit
edgefit.names=['T_EG0','T_ETO','T_ESL']
names=edgefit.names
x0=np.array([-16.96,-27.0,0.506]); bnd=[(-40,0),(-50,-5),(0.1,1.5)]
minimize(cost,x0,method='Powell',bounds=bnd,options={'maxfev':50,'xtol':0.1,'ftol':2e-3})
