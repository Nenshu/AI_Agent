import os

def write_file(working_directory, file_path, content):
    try:
        working_abs = os.path.realpath(os.path.abspath(working_directory))
        full_path = os.path.realpath(os.path.abspath(os.path.join(working_abs, file_path)))

        # Guardrail: ensure path is inside working directory
        if os.path.commonpath([working_abs, full_path]) != working_abs:
            return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'

        # Ensure parent directories exist
        parent_dir = os.path.dirname(full_path)
        if parent_dir and not os.path.exists(parent_dir):
            os.makedirs(parent_dir, exist_ok=True)

        # Write / overwrite content
        with open(full_path, "w", encoding="utf-8") as f:
            f.write(content)

        return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'

    except Exception as e:
        return f"Error: {str(e)}"

