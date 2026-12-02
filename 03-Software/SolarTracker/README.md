# SHINE | Solar Tracking Laboratory

## Overview

The SHINE Solar Tracking Laboratory is a Python-based engineering
software platform developed for the Solar Harvesting Innovations
for New Ecosystems (SHINE) project at Texas A&M University.

The software is designed to predict solar movement, evaluate solar
resource availability, simulate dual-axis concentrator tracking,
and support future hardware integration.

The current version operates entirely in simulation. No physical
hardware is required.

## Current Features

- Location, date, and time-based solar position calculations
- Interactive 3D solar trajectory visualization
- Predictive solar tracking up to 72 hours in advance
- Timestamped azimuth and elevation reference setpoints
- Historical weather and forecast analysis
- Direct normal irradiance (DNI) analysis
- Simulated photodiode feedback
- Dual-axis motor movement simulation
- Predictive vs. hybrid tracking comparison
- Angular tracking error and RMSE analysis
- Focal-point displacement calculations
- Estimated optical power
- CSV data export
- Interfaces reserved for future ESP32 integration

## Getting Started

### Prerequisites

- Python 3.10 or newer (recommended)
- Git
- VS Code (recommended but not required)
- Internet connection for installation and weather data

### Step 1: Clone the Repository

Open a terminal and run:

```bash
git clone https://github.com/Prayag-Peram/SHINE-Solar-Harvesting.git
cd SHINE-Solar-Harvesting/03-Software/SolarTracker
```

If you already have the repository cloned, navigate to the
SolarTracker directory and run:

```bash
git pull origin main
```

### Step 2: Create a Virtual Environment

macOS / Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Windows (PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### Step 3: Install Dependencies

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### Step 4: Launch the Application

```bash
python -m streamlit run app.py
```

The application should automatically open in your browser.

If it does not, navigate to:

http://localhost:8501

If Streamlit requests an email address, you may leave it blank
and press Enter.

To stop the application, press Ctrl+C in the terminal.

## Using the Application

### 1. Solar Tracking

Calculate solar azimuth and elevation using geographic coordinates,
date, time, and time zone.

The default location is College Station, Texas.

Use the interactive 3D visualization to examine the daily solar
trajectory and desired concentrator orientation.

Use Refresh current time to update the live solar position.

### 2. Weather & Resources

Retrieve historical weather or forecast data through Open-Meteo.

Available analysis includes:

- Direct normal irradiance
- Cloud coverage
- Estimated eligible operating hours
- Historical and forecast solar resource availability

Historical dates should generally be at least one week old
to ensure archive availability.

### 3. Tracking Simulator

Simulate the behavior of a dual-axis solar concentrator.

Adjust parameters including:

- Azimuth and elevation alignment bias
- Photodiode sensor noise
- Motor angular speed
- Simulated cloud coverage

Compare predictive tracking against hybrid tracking with
simulated photodiode feedback.

### 4. Engineering Analysis

Evaluate simulated system performance using:

- Angular root mean square error (RMSE)
- Maximum angular tracking error
- Estimated focal-point displacement
- Estimated optical power

Optical power is estimated using DNI, lens aperture area,
and assumed optical efficiency.

### 5. Hardware Interfaces

Provides a framework for future integration with:

- ESP32 microcontroller
- Photodiode sensors
- Azimuth and elevation motors
- Rotary encoders

Manual quadrant sensor inputs can be used to test the
photodiode error calculation.

Physical motor commands are currently disabled.

### 6. Predictive Tracking

Generate future solar tracking reference trajectories.

Users can:

- Predict solar positions up to 72 hours ahead
- Select a tracking setpoint interval
- Set a minimum operating elevation
- Examine the predicted trajectory in 3D
- Move through future positions using a time-step slider
- Analyze required angular tracking rates
- Export reference schedules as CSV files

These reference schedules will support future motor trajectory
planning and closed-loop tracking development.

## Recommended Demonstration

1. Launch the application.
2. Select College Station, Texas, or another location.
3. Examine the daily solar trajectory.
4. Open Predictive tracking and select a 24-hour prediction.
5. Move the trajectory slider to observe future solar positions.
6. Open Weather & resources and load historical weather data.
7. Open Tracking simulator and adjust alignment bias and noise.
8. Compare predictive and hybrid tracking performance.
9. Review the Engineering analysis results.
10. Export a predictive tracking schedule.

## Software Architecture

```text
SolarTracker/
├── app.py
├── README.md
├── requirements.txt
├── shine/
│   ├── __init__.py
│   ├── solar.py
│   ├── weather.py
│   ├── tracking.py
│   ├── simulation.py
│   ├── prediction.py
│   └── hardware.py
└── tests/
    └── test_core.py
```

| File | Purpose |
| --- | --- |
| app.py | Interactive Streamlit dashboard |
| solar.py | Solar position and trajectory calculations |
| weather.py | Weather retrieval and resource analysis |
| tracking.py | Hybrid tracking and sensor processing |
| simulation.py | Motor and photodiode simulation |
| prediction.py | Future solar trajectory planning |
| hardware.py | Reserved hardware integration interfaces |
| test_core.py | Core software validation tests |

## Running Automated Tests

From the SolarTracker directory, with the virtual environment
activated, run:

```bash
python -m pytest -q
```

## Technologies

- Python
- Streamlit
- pvlib
- Plotly
- NumPy
- Pandas
- Open-Meteo API
- Pytest

## Future Development

- Continuous real-time solar tracking
- Automatic trajectory playback
- Weather-aware trajectory planning
- ESP32 serial communication
- Physical photodiode calibration
- Encoder feedback
- Closed-loop motor control
- Mechanical travel limits and safety interlocks
- Geographic solar processing feasibility analysis
- Automated wood-burning and thermal processing interface

## Limitations and Safety

This software is currently intended for engineering simulation
and development only.

Solar geometry is calculated using pvlib. Weather information
is modeled data from Open-Meteo, not locally measured conditions.

Motor and photodiode behavior are idealized simulations and
have not been calibrated against the physical SHINE system.

Optical power and focal-point displacement calculations are
estimates, not validated thermal or temperature predictions.

Predictive tracking schedules are geometric references only.
They do not account for physical travel limits, weather-related
safety constraints, or hardware calibration.

Do not execute exported tracking schedules directly on motors.

Physical actuation must remain disabled until hardware calibration,
mechanical limits, communication watchdogs, emergency stops,
and independent safety interlocks have been validated.

## Project

SHINE - Solar Harvesting Innovations for New Ecosystems

Texas A&M University

Interdisciplinary Engineering Capstone Project
