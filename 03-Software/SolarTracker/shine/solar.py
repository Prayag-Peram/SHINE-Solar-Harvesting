"""Solar geometry; azimuth clockwise from north, elevation above horizon."""
import numpy as np
import pandas as pd

def trajectory(lat, lon, day, zone, minutes=5):
    import pvlib
    start = pd.Timestamp(day).tz_localize(zone)
    end = (pd.Timestamp(day)+pd.Timedelta(days=1)).tz_localize(zone)
    times = pd.date_range(start,end,freq=f'{minutes}min',inclusive='left')
    return pvlib.solarposition.get_solarposition(times,lat,lon).rename(columns={'apparent_elevation':'el','azimuth':'az'})[['az','el']]

def position(lat,lon,stamp):
    import pvlib
    if pd.Timestamp(stamp).tzinfo is None: raise ValueError('Timezone required')
    p=pvlib.solarposition.get_solarposition(pd.DatetimeIndex([stamp]),lat,lon).iloc[0]
    return float(p.azimuth),float(p.apparent_elevation)

def vector(az,el):
    a,e=np.radians(az),np.radians(el)
    return np.array([np.cos(e)*np.sin(a),np.cos(e)*np.cos(a),np.sin(e)])

def wrap(angle): return (angle+180)%360-180

def angular_error(a,e,b,f):
    u,v=vector(a,e),vector(b,f)
    return np.degrees(np.arctan2(np.linalg.norm(np.cross(u,v)),np.dot(u,v)))
