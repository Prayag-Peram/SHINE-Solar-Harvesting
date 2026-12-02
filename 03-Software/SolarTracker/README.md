# SHINE Solar Tracking Laboratory V2
Python 3.10+ recommended. Simulation only; no motor commands. From this directory:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```
Open localhost:8501. Use Refresh current time for updated live position. Select a time zone appropriate to the coordinates. Historical weather requires internet; choose dates at least a week old for archive availability. Forecast and archive are modeled data from Open-Meteo, not local measurements. Solar geometry uses pvlib. The simulator uses idealized motor rate limits, biases and quadrant response; it is not validated hardware behavior. Cloud gating in simulation uses the selected synthetic cloud percentage, not the weather API. Optical power and focal shift are estimates, not temperature predictions. The hardware interface deliberately refuses all commands. Before connecting hardware, validate ADC calibration, encoder mapping, limits, communication watchdog, independent emergency stop and safe shutter behavior. Run tests with `python -m pytest -q`. Copy contents into the existing SolarTracker folder after reviewing conflicts; retain legacy code separately if desired.
