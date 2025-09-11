# functions/schemas.py
from google.genai import types

# --- Declarations ---

schema_get_files_info = types.FunctionDeclaration(
    name = "get_files_info",
    description = "Lists files in the specified directory along with their sizes, constrained to the working directory.",
    parameters = types.Schema(
        type = types.Type.OBJECT,
        properties = {
            "directory": types.Schema(
                type = types.Type.STRING,
                description = (
                    "Directory to list from, relative to the working directory. "
                    "If omitted, defaults to '.' (the working directory)."
                ),
            ),
        },
    ),
)

schema_get_file_content = types.FunctionDeclaration(
    name = "get_file_content",
    description = "Reads and returns the contents of a file (truncated if too long), constrained to the working directory.",
    parameters = types.Schema(
        type = types.Type.OBJECT,
        properties = {
            "file_path": types.Schema(
                type = types.Type.STRING,
                description = "Path to the file, relative to the working directory.",
            ),
        },
        required = ["file_path"],
    ),
)

schema_run_python_file = types.FunctionDeclaration(
    name = "run_python_file",
    description = "Executes a Python file with optional CLI arguments; returns captured stdout/stderr.",
    parameters = types.Schema(
        type = types.Type.OBJECT,
        properties = {
            "file_path": types.Schema(
                type = types.Type.STRING,
                description = "Python file to execute, relative to the working directory.",
            ),
            "args": types.Schema(
                type = types.Type.ARRAY,
                items = types.Schema(type=types.Type.STRING),
                description = "Optional list of string arguments to pass to the script.",
            ),
        },
        required = ["file_path"],
    ),
)

schema_write_file = types.FunctionDeclaration(
    name = "write_file",
    description = "Writes or overwrites a file with provided content, constrained to the working directory.",
    parameters = types.Schema(
        type = types.Type.OBJECT,
        properties = {
            "file_path": types.Schema(
                type = types.Type.STRING,
                description = "Path to write (created if missing), relative to the working directory.",
            ),
            "content": types.Schema(
                type = types.Type.STRING,
                description = "Text content to write to the file.",
            ),
        },
        required = ["file_path", "content"],
    ),
)

# --- Tool registry exposed to main.py ---
available_functions = types.Tool(
    function_declarations = [
        schema_get_files_info,
        schema_get_file_content,
        schema_run_python_file,
        schema_write_file,
    ]
)

