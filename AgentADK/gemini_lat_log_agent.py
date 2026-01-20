from google import genai
from google.genai import types
import json
import os
from dotenv import load_dotenv

# MUST be first
load_dotenv()
# Initialize Gemini client (API key must be set in environment)
# Debug print (temporary)
#print("GEMINI_API_KEY:", os.environ.get("GEMINI_API_KEY"))

# === Gemini SDK client ===
# Use the GOOGLE_API_KEY environment variable
gclient = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

def get_lat_lon(city: str):
    prompt = f"""
    Return the latitude and longitude for the city "{city}".
    Respond ONLY with valid JSON, no markdown, no explanation.
    {{
      "lat": number,
      "lon": number
    }}
    """

    response = gclient.models.generate_content(
        model="gemini-2.5-flash-lite",
        contents=prompt,
        config=types.GenerateContentConfig(
            temperature=0,
            response_mime_type="application/json"
        )
    )

    #print("response ",response)

    # ✅ Gemini guarantees JSON when response_mime_type is set
    data = json.loads(response.candidates[0].content.parts[0].text)
    #print("response ",data)
    return data


if __name__ == "__main__":
    city = input("Enter city name: ").strip()
    get_lat_lon(city)

