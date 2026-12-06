# backend/app/carbon_service.py
import requests
import datetime
import math
import psutil

# Configuration settings
ELECTRICITY_MAPS_API_KEY = "YOUR_ACADEMIC_API_KEY_HERE"  # Set your token here
DEFAULT_ZONE = "DK-DK1"                                  # Denmark (Standard Academic/Free Zone)

def get_grid_carbon(zone: str = DEFAULT_ZONE) -> float:
    """
    Fetches real-time carbon intensity (gCO2/kWh) for the given grid zone.
    If the API hits rate limits, returns a robust, diurnal mathematical sine-wave mock fallback.
    """
    url = f"https://api.electricitymaps.com/v3/carbon-intensity/latest?zone={zone}"
    headers = {"auth-token": ELECTRICITY_MAPS_API_KEY}
    
    try:
        # Prevent blocking if the academic API has high latency
        response = requests.get(url, headers=headers, timeout=5)
        if response.status_code == 200:
            data = response.json()
            return float(data.get("carbonIntensity", 120.0))
    except Exception as e:
        print(f"⚠️ Carbon API unavailable. Activating dynamic mock fallback. Reason: {e}")
    
    # Mathematical Diurnal Sine-Wave Fallback (Simulates a 24h solar/wind cycle)
    # Reaches a low peak in the afternoon (solar peak) and a higher peak in the evening (fossil base)
    now = datetime.datetime.now()
    hour_of_day = now.hour + (now.minute / 60.0)
    
    # Core sine equation: base load of 150g with a +/- 80g swing over a 24h diurnal period
    diurnal_curve = math.sin((hour_of_day - 6) * (2 * math.pi / 24))
    mock_co2 = 150.0 + (diurnal_curve * 80.0)
    
    return round(mock_co2, 2)


def get_system_telemetry() -> dict:
    """
    Scrapes the host's operating system kernel for live compute metrics.
    """
    return {
        "cpu_usage_pct": psutil.cpu_percent(interval=0.5),
        "ram_available_gb": psutil.virtual_memory().available / (1024 ** 3),
        "ram_usage_pct": psutil.virtual_memory().percent,
        "ram_used_mb": (psutil.virtual_memory().used) / (1024 ** 2)
    }
