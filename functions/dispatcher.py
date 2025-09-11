from google.genai import types

from functions.get_files_info import get_files_info
from functions.get_file_content import get_file_content
from functions.write_file import write_file
from functions.run_python_file import run_python_file

WORKING_DIR = "calculator"  # hard-coded guardrail

FUNC_MAP = {
    "get_files_info": get_files_info,
    "get_file_content": get_file_content,
    "write_file": write_file,
    "run_python_file": run_python_file,
}

def call_function(function_call_part, verbose: bool = False) -> types.Content:
    """
    Executes one of our registered functions based on a genai.types.FunctionCall.
    Returns a types.Content with a function_response (result or error).
    """
    function_name = function_call_part.name
    args = dict(function_call_part.args or {})

    if verbose:
        print(f"Calling function: {function_name}({args})")
    else:
        print(f" - Calling function: {function_name}")


    args["working_directory"] = WORKING_DIR


    if function_name == "get_files_info":
        args.setdefault("directory", ".")

    func = FUNC_MAP.get(function_name)
    if func is None:
        return types.Content(
            role="tool",
            parts=[types.Part.from_function_response(
                name=function_name,
                response={"error": f"Unknown function: {function_name}"},
            )],
        )

    try:
        function_result = func(**args)
    except Exception as e:
        function_result = f"Error: {e}"

    return types.Content(
        role="tool",
        parts=[types.Part.from_function_response(
            name=function_name,
            response={"result": function_result},
        )],
    )

