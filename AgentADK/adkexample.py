import os
import anyio
from dotenv import load_dotenv

from google import genai
from google.adk import Agent
from google.genai import types

from mcp.client.stdio import stdio_client, StdioServerParameters
from mcp.client.session import ClientSession

# -------------------------------
# 1️⃣ Load environment
# -------------------------------
load_dotenv()
client = genai.Client(
    api_key=os.environ["GEMINI_API_KEY"]
)

# -------------------------------
# 2️⃣ Define ADK agent
# -------------------------------
agent = Agent(
    name="weather_agent",
    model="gemini-2.5-flash-lite",
)
agent.tools = {
    "get_weather": "MCP tool via session.call_tool"
}


# -------------------------------
# 3️⃣ Gemini helper functions
# -------------------------------
async def ask_gemini_decision(user_input: str) -> str:
    """
    Ask Gemini whether to call the weather tool.
    Returns city name or 'NONE'.
    """
    prompt = f"""
You are an agent with access to a weather tool get_weather(city).
If this query needs weather info, output ONLY the city name.
Otherwise, output NONE.
User query: {user_input}
"""
    gclient = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))
    response = gclient.models.generate_content(
        model="gemini-2.5-flash-lite",
        contents=prompt,
        config=types.GenerateContentConfig(temperature=0)
    )
    return response.text.strip()

async def ask_gemini_text(user_input: str, weather_info: str | None) -> str:
    """
    Ask Gemini to turn user_input + weather_info into natural text.
    """
    prompt = f"""
User: {user_input}
Weather info: {weather_info}

Write a natural response.
"""
    gclient = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))
    response = gclient.models.generate_content(
        model="gemini-2.5-flash-lite",
        contents=prompt,
        config=types.GenerateContentConfig(temperature=0.7)
    )
    return response.text.strip()


async def decide_tool(user_input: str) -> str:
    prompt = f"""
You have two tools:
1. get_weather(city)
2. get_news(topic)

Respond with ONLY:
WEATHER or NEWS or NONE

User: {user_input}
"""
    gclient = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))
    resp = gclient.models.generate_content(
        model="gemini-2.5-flash-lite",
        contents=prompt
    )
    return resp.text.strip()

# -------------------------------
# 4️⃣ MCP Agent loop
# -------------------------------
async def run_agent():
    # Start MCP server automatically
    weather_server = StdioServerParameters(
        command="python",
        args=["weather_mcp_server_adk.py"],  # MCP server file
    )
    news_server = StdioServerParameters(
        command="python",
        args=["news_mcp_server.py"], #News MCP Server
    )


    async with stdio_client(weather_server) as (wr, ww), \
               stdio_client(news_server) as (nr, nw):

        async with ClientSession(wr, ww) as weather_session, \
                   ClientSession(nr, nw) as news_session:

            await weather_session.initialize()
            await news_session.initialize()
            while True:
                user_input = input("\nYou: ")
                if user_input.lower() in ("exit", "quit"):
                    break

                decision = await decide_tool(user_input)
                weather_data = None
                # --- Step 1: Decide if we need to call weather handler ---
                if decision and decision.upper() == "WEATHER":
                    print("Inside the decision:",decision)
                    weather_data = await handle_weather(weather_session,user_input)
                print("\nAgent:", weather_data)

async def handle_weather(weather_session, user_input: str) -> str:
    city = await ask_gemini_decision(user_input)
    print("CITY NAME IS ",city)
    weather_data = None
    if city and city.upper() != "NONE":
        try:
            # Call MCP tool via session
            result = await weather_session.call_tool(
                "get_weather",
                {"city": city}
            )
            weather_data = str(result.content)
        except Exception as e:
            weather_data = f"Error calling weather: {e}"
        # --- Step 2: Ask Gemini for final response ---
    return await ask_gemini_text(user_input, weather_data)
   
    
# -------------------------------
# 5️⃣ Entry point
# -------------------------------
if __name__ == "__main__":
    anyio.run(run_agent)
