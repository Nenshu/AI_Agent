# Imports
import sys
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

# Load env/create client
load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

if len(sys.argv) < 2:
    print("Error: no prompt provided")
    sys.exit(1)

verbose = "--verbose" in sys.argv

# Remove the flag from the args before joining into the prompt
args = [arg for arg in sys.argv[1:] if arg != "--verbose"]
prompt = " ".join(args)

messages = [
        types.Content(role="user", parts=[types.Part(text=prompt)]),
]


response = client.models.generate_content(
        model='gemini-2.0-flash-001', 
        contents = messages,
)

print(response.text)

if verbose:
    print(f"User prompt: {prompt}")
    print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
    print(f"Response tokens: {response.usage_metadata.candidates_token_count}")




