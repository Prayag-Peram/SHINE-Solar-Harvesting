import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from datetime import datetime,timedelta
from zoneinfo import ZoneInfo,available_timezones
from shine.solar import trajectory,position,vector
from shine.weather import fetch,daily_summary
from shine.simulation import simulate
from shine.tracking import quadrant_error
from shine.hardware import ESP32
from shine.prediction import schedule
st.set_page_config(page_title='SHINE Solar Laboratory',layout='wide')
st.title('SHINE | Solar Tracking Laboratory')
st.caption('Engineering simulation • Physical motor commands disabled')
with st.sidebar:
    st.header('Site & time')
    lat=st.number_input('Latitude',-90.,90.,30.62,format='%.4f'); lon=st.number_input('Longitude',-180.,180.,-96.34,format='%.4f')
    zones=sorted(available_timezones()); zone=st.selectbox('Time zone',zones,index=zones.index('America/Chicago'))
    now=datetime.now(ZoneInfo(zone)); live=st.checkbox('Use current local time',True)
    day=now.date() if live else st.date_input('Date',now.date()); clock=now.time().replace(tzinfo=None) if live else st.time_input('Time',now.time().replace(tzinfo=None))
    st.button('Refresh current time'); focal=st.number_input('Focal length (m)',.01,10.,.5); area=st.number_input('Lens aperture (m²)',.01,20.,.25); efficiency=st.slider('Assumed optical efficiency',0.,1.,.7)
try: stamp=pd.Timestamp(datetime.combine(day,clock)).tz_localize(zone,ambiguous='raise',nonexistent='raise')
except Exception: st.error('Selected time is ambiguous or nonexistent due to daylight saving. Choose another time.'); st.stop()
@st.cache_data
def get_path(lat,lon,day,zone,minutes=5): return trajectory(lat,lon,day,zone,minutes)
@st.cache_data(ttl=900)
def get_weather(lat,lon,start,end,archive): return fetch(lat,lon,start,end,archive)
path=get_path(lat,lon,day,zone); az,el=position(lat,lon,stamp)
a,b,c,d,e,f=st.tabs(['Solar tracking','Weather & resources','Tracking simulator','Engineering analysis','Hardware interfaces','Predictive tracking'])
with a:
    cols=st.columns(3); cols[0].metric('Azimuth',f'{az:.2f}°'); cols[1].metric('Elevation',f'{el:.2f}°'); cols[2].metric('Solar state','Above horizon' if el>0 else 'Below horizon')
    st.caption(f'Solar position at {stamp.isoformat()} • Refresh to update live time')
    visible=path[path.el>=0]; xyz=np.array([vector(x,y) for x,y in zip(visible.az,visible.el)]).reshape(-1,3); v=vector(az,el)
    fig=go.Figure(); fig.add_scatter3d(x=xyz[:,0],y=xyz[:,1],z=xyz[:,2],mode='lines',name='Daylight path'); fig.add_scatter3d(x=[0,v[0]],y=[0,v[1]],z=[0,v[2]],mode='lines+markers',name='Sun / desired optical axis')
    ring=np.linspace(0,2*np.pi,100); fig.add_scatter3d(x=np.cos(ring),y=np.sin(ring),z=np.zeros(100),mode='lines',name='Horizon'); fig.update_layout(scene=dict(xaxis_title='East',yaxis_title='North',zaxis_title='Up',aspectmode='cube',xaxis_range=[-1,1],yaxis_range=[-1,1],zaxis_range=[-1,1]),height=480); st.plotly_chart(fig,use_container_width=True)
    st.line_chart(path.rename(columns={'az':'Azimuth','el':'Elevation'})); st.download_button('Export daily trajectory',path.to_csv(),'solar_trajectory.csv')
with b:
    st.write('Historical modeled weather or forecast; not measured local irradiance.')
    archive=st.radio('Source',['Historical archive','Forecast'],horizontal=True)=='Historical archive'; default=now.date()-timedelta(days=14) if archive else now.date(); start=st.date_input('Start date',default,key='ws'); end=st.date_input('End date',default+timedelta(days=6),key='we'); min_dni=st.slider('Minimum DNI (W/m²)',0,1000,350); max_cloud=st.slider('Maximum cloud cover (%)',0,100,60)
    if st.button('Load weather'): 
        if end<start or (end-start).days>366: st.error('Choose a valid range of at most 367 days.')
        else:
            try: st.session_state.weather=(lat,lon,start,end,archive,get_weather(lat,lon,start,end,archive))
            except Exception as exc: st.error(f'Weather unavailable: {exc}')
    saved=st.session_state.get('weather'); weather=saved[-1] if saved and saved[:5]==(lat,lon,start,end,archive) else None
    if weather is not None:
        local=weather.tz_convert(zone); st.line_chart(local[['dni']]); st.line_chart(local[['cloud']]); st.dataframe(daily_summary(weather,zone,min_dni,max_cloud)); st.caption('Eligible hours use hourly DNI/cloud thresholds only; partial days and missing observations are possible.'); st.download_button('Export weather',local.to_csv(),'weather.csv')
with c:
    st.write('Idealized dual-axis motor and quadrant sensor simulation. No hardware attached.')
    x,y,z=st.columns(3); bias=x.slider('Azimuth bias (°)',-3.,3.,1.); eb=y.slider('Elevation bias (°)',-3.,3.,-.6); noise=z.slider('Sensor noise (counts)',0.,100.,5.); speed=x.slider('Motor speed (°/s)',.01,1.,.2); cloud=y.slider('Simulated cloud (%)',0,100,20)
    simpath=get_path(lat,lon,day,zone,1); simpath=simpath[simpath.el>=10]
    if simpath.empty: st.warning('No sun above 10° on this day.'); result=pd.DataFrame(); baseline=pd.DataFrame()
    else:
        result=simulate(simpath,bias,eb,noise,speed,cloud,True,focal=focal); baseline=simulate(simpath,bias,eb,noise,speed,cloud,False,focal=focal)
        st.line_chart(pd.DataFrame({'Hybrid error':result.error_deg,'Predictive error':baseline.error_deg})); st.line_chart(result[['sun_el','actual_el','target_el']]); st.line_chart(result[['q1','q2','q3','q4']]); st.dataframe(result.tail(10)); st.download_button('Export simulation',result.to_csv(),'simulation.csv')
with d:
    st.subheader('Tracking performance')
    if not result.empty:
        p,q,r=st.columns(3); p.metric('Hybrid angular RMSE',f'{np.sqrt(np.mean(result.error_deg**2)):.3f}°'); q.metric('Predictive RMSE',f'{np.sqrt(np.mean(baseline.error_deg**2)):.3f}°'); r.metric('Maximum hybrid error',f'{result.error_deg.max():.3f}°'); st.line_chart(result[['focal_mm']]); st.caption('Focal shift = f tan(error); ideal geometry, simulated data only.')
    dni=st.number_input('Assumed direct normal irradiance (W/m²)',0.,1500.,800.); st.metric('Estimated optical power before thermal losses',f'{dni*area*efficiency:.1f} W'); st.caption('P = DNI × aperture × optical efficiency; assumes normal incidence. Not a temperature or safety prediction.')
with e:
    st.warning('ESP32, motors, encoders and photodiodes are disconnected. Physical actuation is disabled.')
    st.write('Reserved telemetry: four calibrated quadrant channels, encoder azimuth/elevation, timestamp.'); cols=st.columns(4); readings=[col.number_input(f'Q{i+1}',0.,4095.,250.,key=f'q{i}') for i,col in enumerate(cols)]; err=quadrant_error(readings)
    st.write('Manual sensor input:', {'horizontal_error':err[0],'vertical_error':err[1],'total':err[2]} if err else 'Invalid or saturated readings'); st.caption('Motor signs, optical calibration, limits and fail-safe shutter/interlocks must be validated before hardware operation.')

with f:
    st.subheader('Predictive solar trajectory planner')
    st.caption('Astronomical reference schedule starting at the selected site and time. Simulation only; no motor commands.')
    cols=st.columns(3)
    hours=cols[0].slider('Prediction horizon (hours)',1,72,24)
    seconds=cols[1].selectbox('Setpoint interval (seconds)',[10,30,60,120,300],index=2)
    minimum=cols[2].slider('Minimum operating elevation (degrees)',0,45,10)
    plan=schedule(lat,lon,stamp,hours,seconds,minimum)
    valid=plan[plan.above_minimum]
    idx=st.slider('Trajectory playback step',0,len(plan)-1,0)
    row=plan.iloc[idx]; selected=plan.index[idx]
    st.write(f'Predicted time: {selected.isoformat()}')
    m=st.columns(3); m[0].metric('Predicted azimuth',f'{row.azimuth_deg:.2f}°'); m[1].metric('Predicted elevation',f'{row.elevation_deg:.2f}°'); m[2].metric('Reference status','Eligible' if row.above_minimum else 'Below operating limit')
    xyz=np.array([vector(x,y) for x,y in zip(plan.azimuth_deg,plan.elevation_deg)])
    shown=xyz.copy(); shown[~plan.above_minimum.to_numpy()]=np.nan
    v=xyz[idx]; fig=go.Figure()
    fig.add_scatter3d(x=shown[:,0],y=shown[:,1],z=shown[:,2],mode='lines',name='Future eligible path')
    fig.add_scatter3d(x=[0,v[0]],y=[0,v[1]],z=[0,v[2]],mode='lines+markers',name='Selected sun direction')
    ring=np.linspace(0,2*np.pi,100); fig.add_scatter3d(x=np.cos(ring),y=np.sin(ring),z=np.zeros(100),mode='lines',name='Horizon')
    fig.update_layout(scene=dict(xaxis_title='East',yaxis_title='North',zaxis_title='Up',aspectmode='cube',xaxis_range=[-1,1],yaxis_range=[-1,1],zaxis_range=[-1,1]),height=500)
    st.plotly_chart(fig,use_container_width=True)
    st.line_chart(plan[['reference_azimuth_deg','reference_elevation_deg']]); st.line_chart(plan[['azimuth_rate_deg_s','elevation_rate_deg_s']])
    st.write('Upcoming reference setpoints'); st.dataframe(plan.iloc[idx:idx+20])
    st.download_button('Export predictive reference schedule',plan.to_csv(),'predictive_schedule.csv')
    st.caption('Rates are geometric finite differences, not motor speeds. Azimuth wraps at north. Weather, travel limits, calibration and safety interlocks are not applied; never execute this CSV directly on hardware.')
