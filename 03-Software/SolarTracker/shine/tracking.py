from dataclasses import dataclass
import math
from .solar import wrap

def quadrant_error(q,minimum=100,saturation=4090):
    if len(q)!=4 or any(not math.isfinite(v) or v<0 or v>=saturation for v in q): return None
    a,b,c,d=q; total=sum(q)
    if total<minimum: return None
    return ((b+d-a-c)/total,(a+b-c-d)/total,total)

@dataclass
class Settings:
    gain:float=.6
    alpha:float=.3
    deadband:float=.025
    max_offset:float=3
    correction_interval:float=30
    recalibration_delay:float=120
    recalibration_cooldown:float=300
    min_elevation:float=10

class Controller:
    """Stateful simulation controller. No hardware commands."""
    def __init__(self,cfg=None):
        self.cfg=cfg or Settings(); self.offset=[0.,0.]; self.filtered=None; self.since=None; self.last=-math.inf; self.recal=-math.inf
    def target(self,az,el): return ((az+self.offset[0])%360,max(-90,min(90,el+self.offset[1])))
    def update(self,t,az,el,q,good_weather):
        c=self.cfg; err=quadrant_error(q)
        if el<c.min_elevation or not good_weather or err is None:
            self.filtered=None; self.since=None
            return self.target(az,el), 'LOW_SUN' if el<c.min_elevation else ('WEATHER_GATE' if not good_weather else 'INVALID_SENSOR')
        self.filtered=tuple(err[:2]) if self.filtered is None else tuple(c.alpha*x+(1-c.alpha)*y for x,y in zip(err,self.filtered))
        mis=max(map(abs,self.filtered))>c.deadband
        self.since=(t if self.since is None else self.since) if mis else None
        mode='TRACKING'
        if mis and t-self.last>=c.correction_interval:
            self.last=t; self.offset=[max(-c.max_offset,min(c.max_offset,o+c.gain*f)) for o,f in zip(self.offset,self.filtered)]; mode='CORRECTION'
        if self.since is not None and t-self.since>=c.recalibration_delay and t-self.recal>=c.recalibration_cooldown:
            self.recal=t; mode='RECALIBRATION_REQUEST'
        return self.target(az,el),mode
