import numpy as np
import pandas as pd
from .solar import wrap,angular_error
from .tracking import Controller,Settings

def simulate(path,az_bias=1.,el_bias=-.6,noise=5.,speed=.2,cloud=20.,hybrid=True,seed=42,focal=.5):
    rng=np.random.default_rng(seed); ctrl=Controller(Settings()); rows=[]; actual=None; prev=None
    for stamp,row in path.iterrows():
        az,el=float(row.az),float(row.el); t=stamp.timestamp(); dt=0 if prev is None else t-prev; prev=t
        cmd=ctrl.target(az,el) if hybrid else (az,el)
        if actual is None: actual=[(cmd[0]-az_bias)%360,cmd[1]-el_bias]
        else:
            actual[0]=(actual[0]+np.clip(wrap(cmd[0]-az_bias-actual[0]),-speed*dt,speed*dt))%360
            actual[1]+=np.clip(cmd[1]-el_bias-actual[1],-speed*dt,speed*dt)
        x=np.clip(wrap(az-actual[0])/3,-.95,.95); y=np.clip((el-actual[1])/3,-.95,.95); intensity=1000*(1-cloud/105) if el>0 else 0
        q=np.maximum(0,np.array([(1-x)*(1+y),(1+x)*(1+y),(1-x)*(1-y),(1+x)*(1-y)])*intensity/4+rng.normal(0,noise,4))
        if hybrid: _,mode=ctrl.update(t,az,el,q,cloud<=60)
        else: mode='PREDICTIVE'
        err=angular_error(az,el,*actual)
        rows.append(dict(sun_az=az,sun_el=el,target_az=cmd[0],target_el=cmd[1],actual_az=actual[0],actual_el=actual[1],error_deg=err,focal_mm=1000*focal*np.tan(np.radians(err)) if err<80 else np.nan,mode=mode,q1=q[0],q2=q[1],q3=q[2],q4=q[3]))
    return pd.DataFrame(rows,index=path.index)
