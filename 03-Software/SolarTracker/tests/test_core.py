import pytest
import pandas as pd
from shine.solar import angular_error,wrap
from shine.tracking import quadrant_error,Controller
from shine.simulation import simulate
from shine.hardware import ESP32

def test_geometry():
    assert angular_error(359,0,1,0)==pytest.approx(2); assert wrap(359)==-1

def test_sensor():
    assert quadrant_error([250]*4)==(0,0,1000); assert quadrant_error([4095]*4) is None

def test_gate():
    c=Controller(); c.update(0,180,40,[100,400,100,400],False); assert c.offset==[0,0]

def test_sim():
    p=pd.DataFrame({'az':[180]*60,'el':[40]*60},index=pd.date_range('2026-01-01',periods=60,freq='min',tz='UTC')); a=simulate(p,noise=0); b=simulate(p,noise=0,hybrid=False); assert a.error_deg.tail(10).mean()<b.error_deg.tail(10).mean()

def test_hardware():
    with pytest.raises(RuntimeError): ESP32().command(180,40)
