"""Future solar reference schedule, not executable motor commands."""
import numpy as np
import pandas as pd
from .solar import wrap


def schedule(lat, lon, start, hours=24, seconds=60, minimum_elevation=10):
    import pvlib
    start = pd.Timestamp(start)
    if start.tzinfo is None or hours <= 0 or seconds <= 0:
        raise ValueError('Timezone-aware start and positive duration/interval required')
    times = pd.date_range(start, start + pd.Timedelta(hours=hours), freq=pd.Timedelta(seconds=seconds))
    p = pvlib.solarposition.get_solarposition(times, lat, lon)
    out = pd.DataFrame({'azimuth_deg': p.azimuth, 'elevation_deg': p.apparent_elevation})
    out['above_minimum'] = out.elevation_deg >= minimum_elevation
    dt = out.index.to_series().diff().dt.total_seconds()
    out['azimuth_rate_deg_s'] = wrap(out.azimuth_deg.diff()) / dt
    out['elevation_rate_deg_s'] = out.elevation_deg.diff() / dt
    out['reference_azimuth_deg'] = out.azimuth_deg.where(out.above_minimum)
    out['reference_elevation_deg'] = out.elevation_deg.where(out.above_minimum)
    out.index.name = 'timestamp'
    return out
