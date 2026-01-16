import os
import anyio

from google import genai
from google.genai import types

from mcp.client.stdio import stdio_client, StdioServerParameters
from mcp.client.session import ClientSession
from dotenv import load_dotenv

# MUST be first
load_dotenv()

# Debug print (temporary)
print("GEMINI_API_KEY:", os.environ.get("GEMINI_API_KEY"))

# === Gemini SDK client ===
# Use the GOOGLE_API_KEY environment variable
gclient = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))


def normalize_city(city: str) -> str:
    """
    Use Gemini to normalize a city name.
    Example: "nyc" → "New York City"
    """
    prompt = f"""
Normalize the city name below.
Return ONLY the normalized city name, nothing else.

City: {city}
"""
    response = gclient.models.generate_content(
        model="gemini-1.5-flash",
        contents=prompt,
        config=types.GenerateContentConfig(
            temperature=0,
            max_output_tokens=20,
        ),
    )
    print("city name:", response.text.strip())
    return response.text.strip()


async def ask_gemini_decision(user_input: str) -> str:
    """
    Ask Gemini (via SDK) whether to call the weather tool.
    Returns a city name or 'NONE'.
    """
    prompt = f"""
You are an agent with access to a weather tool get_weather(city).
If this query needs weather info, output ONLY the city name.
Otherwise, output NONE.
User query: {user_input}
"""
    # Generate text using Gemini
    response = gclient.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config=types.GenerateContentConfig(temperature=0)
    )

    # SDK returns .text as the generated string
    decision = response.text.strip()
    return decision

async def ask_gemini_text(user_input: str, weather_info: str | None) -> str:
    """
    Ask Gemini to turn user_input + weather_info into a natural reply.
    """
    prompt = f"""
User: {user_input}
Weather info: {weather_info}

Write a natural response.
"""
    response = gclient.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config=types.GenerateContentConfig(temperature=0.7)
    )
    return response.text.strip()

# === MCP Agent ===
async def run_agent():
    server = StdioServerParameters(
        command="python",
        args=["weather_mcp_server.py"],
    )

    async with stdio_client(server) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            tools = await session.list_tools()
            print("Available tools:", [t.name for t in tools.tools])

            while True:
                user_input = input("\nYou: ")
                if user_input.lower() in ("exit", "quit"):
                    break

                city = await ask_gemini_decision(user_input)

                weather_data = None
                if city and city.upper() != "NONE":
                    try:
                        result = await session.call_tool(
                            "get_weather",
                            {"city": city}
                        )
                        weather_data = str(result.content)
                    except Exception as e:
                        weather_data = f"Error calling weather: {e}"

                # Ask Gemini SDK to format final text
                final_text = await ask_gemini_text(user_input, weather_data)
                print("\nAgent:", final_text)


if __name__ == "__main__":
    anyio.run(run_agent)
