"""Reserved interfaces. No serial writes or physical actuation."""
from dataclasses import dataclass
from typing import Optional
@dataclass
class Telemetry:
    quadrants:Optional[tuple]=None
    encoder_az:Optional[float]=None
    encoder_el:Optional[float]=None
    timestamp:Optional[str]=None
class ESP32:
    connected=False
    def read(self): return Telemetry()
    def command(self,az,el): raise RuntimeError('Physical actuation disabled; hardware validation required')
