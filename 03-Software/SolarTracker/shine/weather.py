"""Open-Meteo modeled weather, not local sensor measurements."""
import pandas as pd
import requests

def fetch(lat,lon,start,end,archive=False):
    host='https://archive-api.open-meteo.com/v1/archive' if archive else 'https://api.open-meteo.com/v1/forecast'
    r=requests.get(host,params={'latitude':lat,'longitude':lon,'start_date':str(start),'end_date':str(end),'timezone':'UTC','hourly':'direct_normal_irradiance,cloud_cover,temperature_2m,wind_speed_10m'},timeout=15)
    r.raise_for_status(); h=r.json()['hourly']; df=pd.DataFrame(h)
    df.index=pd.to_datetime(df.pop('time'),utc=True)
    return df.rename(columns={'direct_normal_irradiance':'dni','cloud_cover':'cloud','temperature_2m':'temp','wind_speed_10m':'wind'}).apply(pd.to_numeric,errors='coerce')

def daily_summary(df,zone,min_dni=350,max_cloud=60):
    d=df.tz_convert(zone).copy(); valid=d.dni.notna() & d.cloud.notna()
    d['eligible']=((d.dni>=min_dni)&(d.cloud<=max_cloud)).where(valid)
    return d.resample('D').agg(dni_kwh_m2=('dni',lambda x:x.sum(min_count=1)/1000),eligible_hours=('eligible',lambda x:x.sum(min_count=1)),available_hours=('dni','count'))
