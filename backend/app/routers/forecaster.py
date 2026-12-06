import httpx
import os
from datetime import datetime, timezone, timedelta
from typing import List, Dict, Any

# In production, pull this from your environment variables
API_KEY = os.getenv("ELECTRICITY_MAPS_API_KEY", "")
ZONE_KEY = "IN-NO"  # e.g., Northern India grid, or "US-CAL-CISO", etc.

# Simple in-memory cache to save energy and API credits
_cache: Dict[str, Any] = {"data": None, "expires_at": None}

async def fetch_carbon_forecast() -> List[Dict[str, Any]]:
    """
    Fetches the 24-hour carbon intensity forecast.
    Falls back to a simulated sinusoidal curve if no API key is provided.
    """
    now = datetime.now(timezone.utc)
    
    # Return cached data if still valid (cache for 30 minutes)
    if _cache["data"] and _cache["expires_at"] and now < _cache["expires_at"]:
        return _cache["data"]

    # 1. Real API Mode (Electricity Maps)
    if API_KEY:
        url = f"https://api.electricitymap.org/v3/carbon-intensity/forecast?zone={ZONE_KEY}"
        headers = {"auth-token": API_KEY}
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get(url, headers=headers)
            if resp.status_code == 200:
                raw = resp.json().get("forecast", [])
                formatted = [
                    {
                        "timestamp": item["datetime"],
                        "carbon_intensity": item["carbonIntensity"],
                        "optimal_window": item["carbonIntensity"] < 200 # Flag clean hours
                    }
                    for item in raw
                ]
                _cache["data"] = formatted
                _cache["expires_at"] = now + timedelta(minutes=30)
                return formatted

    # 2. Local Simulation Mode (Matches real-world diurnal solar/wind curve)
    simulated_data = []
    base_intensity = 450.0  # gCO2/kWh
    for hour in range(24):
        target_time = now + timedelta(hours=hour)
        # Carbon intensity drops during solar peak (midday: 11:00 - 16:00)
        solar_effect = -180 if 10 <= target_time.hour <= 16 else 50
        intensity = round(max(100.0, base_intensity + solar_effect + (hour % 3) * 10), 1)
        
        simulated_data.append({
            "timestamp": target_time.isoformat(),
            "carbon_intensity": intensity,
            "optimal_window": intensity < 350.0
        })

    _cache["data"] = simulated_data
    _cache["expires_at"] = now + timedelta(minutes=15)
    return simulated_data
