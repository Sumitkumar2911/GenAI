from typing import Dict
import httpx

from mcp.server.fastmcp import FastMCP

# Create MCP server
mcp = FastMCP("Weather MCP Server")

# Simple mapping for demo purposes
CITY_COORDS = {
    "london": {"lat": 51.5072, "lon": -0.1276},
    "new york": {"lat": 40.7128, "lon": -74.0060},
    "paris": {"lat": 48.8566, "lon": 2.3522},
    "tokyo": {"lat": 35.6895, "lon": 139.6917},
}


@mcp.tool()
async def get_weather(city: str) -> Dict:
    """
    Get current weather for a city.
    """
    city_key = city.lower()

    if city_key not in CITY_COORDS:
        return {
            "error": f"Unknown city '{city}'. Available: {', '.join(CITY_COORDS)}"
        }

    coords = CITY_COORDS[city_key]

    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": coords["lat"],
        "longitude": coords["lon"],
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


if __name__ == "__main__":
    # Runs over stdio by default (recommended for MCP)
    mcp.run()
