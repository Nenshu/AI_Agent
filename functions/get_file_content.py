import os
from functions.config import MAX_CHARS

def get_file_content(working_directory, file_path):
    try:
        working_abs = os.path.abspath(working_directory)
        full_path = os.path.abspath(os.path.join(working_directory, file_path))

        # Guardrail: stay inside working directory
        if not full_path.startswith(working_abs):
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'

        # Check that it's a file
        if not os.path.isfile(full_path):
            return f'Error: File not found or is not a regular file: "{file_path}"'

        # Read the file safely
        with open(full_path, "r", encoding="utf-8", errors="replace") as f:
            content = f.read()

        # Truncate if too long
        if len(content) > MAX_CHARS:
            return content[:MAX_CHARS] + f'\n[...File "{file_path}" truncated at {MAX_CHARS} characters]'

        return content

    except Exception as e:
        return f"Error: {str(e)}"

