# Imports
import sys
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from functions.schemas import available_functions
from functions.dispatcher import call_function

# Load env/create client
load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

# Choose a model
model_name = "gemini-1.5-flash"

if len(sys.argv) < 2:
    print("Error: no prompt provided")
    sys.exit(1)

verbose = "--verbose" in sys.argv
args = [arg for arg in sys.argv[1:] if arg != "--verbose"]
prompt = " ".join(args)

messages = [
    types.Content(role = "user", parts = [types.Part(text = prompt)]),
]

system_prompt = """
You are a helpful AI coding agent.

When a user asks a question or makes a request, make a function call plan. You can perform the following operations:

- List files and directories
- Read file contents
- Execute Python files with optional arguments
- Write or overwrite files

All paths you provide should be relative to the working directory. You do not need to specify the working directory in your function calls as it is automatically injected for security reasons.
"""

response = client.models.generate_content(
    model = model_name,
    contents = messages,
    config = types.GenerateContentConfig(
        system_instruction=system_prompt,
        tools = [available_functions],
    ),
)

if getattr(response, "function_calls", None):
    for fc in response.function_calls:
        tool_msg = call_function(fc, verbose=verbose)

        if (
            not tool_msg.parts
            or not getattr(tool_msg.parts[0], "function_response", None)
            or not getattr(tool_msg.parts[0].function_response, "response", None)
        ):
            raise RuntimeError("Fatal: tool did not return a function_response.response")

        if verbose:
            print(f"-> {tool_msg.parts[0].function_response.response}")
else:
    print(response.text)

