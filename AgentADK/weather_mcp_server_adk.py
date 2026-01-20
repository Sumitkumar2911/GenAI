from mcp.server.fastmcp import FastMCP
from gemini_lat_log_agent import get_lat_lon
import httpx
from typing import Dict

mcp = FastMCP("weather-server")

@mcp.tool()
async def get_weather(city: str) -> Dict:
    """Get weather for a city"""
    data = {
        "Bangalore": "Sunny, 28°C",
        "Delhi": "Cloudy, 18°C",
        "Mumbai": "Rainy, 25°C"
    }

    city_key = city.lower()
    citycordinate = get_lat_lon(city_key)
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": citycordinate["lat"],
        "longitude": citycordinate["lon"],
        "current_weather": True,
    }

    async with httpx.AsyncClient() as client:
        resp = await client.get(url, params=params)
        resp.raise_for_status()
        data = resp.json()

    current = data.get("current_weather", {})


    return {
        "city": city.title(),
        "temperature_c": current.get("temperature"),
        "windspeed_kmh": current.get("windspeed"),
        "weathercode": current.get("weathercode"),
    }

    #return data.get(city, "No data available")

if __name__ == "__main__":
    mcp.run()
