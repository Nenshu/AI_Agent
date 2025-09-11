# Imports
import sys
import os
import time
import random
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
    types.Content(role="user", parts=[types.Part(text=prompt)]),
]

system_prompt = """
You are a helpful AI coding agent working inside a local project.

CRITICAL BEHAVIOR:
- Before asking the user for more information, ALWAYS inspect the repository with tools.
- Prefer calling tools over guessing. If the user asks about code behavior, first list directories/files, then open the likely files, then answer.
- Do NOT answer until you have opened the relevant source files.

AVAILABLE OPERATIONS:
- List files and directories
- Read file contents
- Execute Python files with optional arguments
- Write or overwrite files

TOOL-USE STRATEGY (must follow):
1) If the task mentions “calculator”, “how does X work”, “explain”, or “debug”:
   a) Call get_files_info with directory='.'.
   b) If a 'pkg' directory exists, call get_files_info with directory='pkg'.
2) If you see relevant files (e.g., pkg/render.py, pkg/calculator.py, main.py), you MUST:
   - Call get_file_content on EACH relevant file (at least 'pkg/render.py' for rendering questions) BEFORE answering.
3) After inspecting code, produce a concise explanation that references which files you looked at.
4) Only if you cannot find relevant files may you ask the user for clarification.

PATH RULES:
- All paths are relative to the working directory.
- Never access paths outside the working directory.

Your responses should:
- Be decisive and grounded in the inspected files (no speculation).
- If tools were used, synthesize a final answer in plain language after reading those files.
"""


# Retry wrapper for transient errors
def generate_with_retries(client, model_name, messages, system_prompt, tools_list, max_retries=5, verbose=False):
    """
    Retries generate_content on transient errors (e.g., 503/UNAVAILABLE) using
    exponential backoff with jitter.
    """
    base = 0.7  # seconds
    for attempt in range(1, max_retries + 1):
        try:
            return client.models.generate_content(
                model=model_name,
                contents=messages,
                config=types.GenerateContentConfig(
                    system_instruction=system_prompt,
                    tools=tools_list,
                ),
            )
        except Exception as e:
            msg = str(e)
            transient = any(s in msg for s in ("503", "UNAVAILABLE", "overloaded", "temporar"))
            if not transient or attempt == max_retries:
                raise
            sleep_for = base * (2 ** (attempt - 1)) + random.uniform(0, 0.3)
            if verbose:
                print(f"(retry {attempt}/{max_retries} after {sleep_for:.2f}s) due to: {msg}")
            time.sleep(sleep_for)

MAX_STEPS = 20
final_text = None

for step in range(MAX_STEPS):
    try:
        response = generate_with_retries(
            client,
            model_name,
            messages,
            system_prompt,
            [available_functions],
            max_retries=5,
            verbose=verbose,
        )

        # Always record the model turn(s)
        candidates = getattr(response, "candidates", None) or []
        for cand in candidates:
            if getattr(cand, "content", None):
                messages.append(cand.content)

        # CRITICAL: handle function calls BEFORE checking .text
        fcs = getattr(response, "function_calls", None) or []
        if fcs:
            for fc in fcs:
                tool_msg = call_function(fc, verbose=verbose)

                if (
                    not tool_msg.parts
                    or not getattr(tool_msg.parts[0], "function_response", None)
                    or not getattr(tool_msg.parts[0].function_response, "response", None)
                ):
                    raise RuntimeError("Fatal: tool did not return a function_response.response")

                fr = tool_msg.parts[0].function_response.response


                # Feed tool result back to the model as a user message
                messages.append(
                    types.Content(
                        role="user",
                        parts=[
                            types.Part.from_function_response(
                                name=fc.name,
                                response=fr,
                            )
                        ],
                    )
                )

                # micro-pause to be nice to the API
                time.sleep(0.15)

            # We handled tool calls this turn; go to next iteration for the model's follow-up
            continue

        # If NO function calls this turn, then check for final text
        if getattr(response, "text", None):
            final_text = response.text
            break

        # Nothing to do (no calls, no text)
        final_text = "No output produced."
        break

    except Exception as e:
        final_text = f"Error while running agent loop: {e}"
        break

print("Final response:" if final_text else "Final response (empty):")
print(final_text or "")

