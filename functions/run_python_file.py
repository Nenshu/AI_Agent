import os
import subprocess

def run_python_file(working_directory, file_path, args=[]):

    try:
        # Resolve/normalize paths and enforce guardrail (stay under working_directory)
        working_root = os.path.realpath(os.path.abspath(working_directory))
        target_path  = os.path.realpath(os.path.abspath(os.path.join(working_root, file_path)))

        if os.path.commonpath([working_root, target_path]) != working_root:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

        if not os.path.exists(target_path):
            return f'Error: File "{file_path}" not found.'

        if not file_path.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file.'

        # Build and run the command
        cmd = ["python3", target_path]
        if args:
            # Pass args as-is (e.g., ["3 + 5"])
            cmd.extend(args)

        completed = subprocess.run(
            cmd,
            cwd=working_root,
            capture_output=True,
            text=True,
            timeout=30,
        )

        stdout = (completed.stdout or "").rstrip("\n")
        stderr = (completed.stderr or "").rstrip("\n")

        if not stdout and not stderr and completed.returncode == 0:
            return "No output produced."

        parts = [f"STDOUT:\n{stdout}", f"STDERR:\n{stderr}"]
        if completed.returncode != 0:
            parts.append(f"Process exited with code {completed.returncode}")
        return "\n\n".join(parts)

    except subprocess.TimeoutExpired as e:
        return f"Error: executing Python file: {e}"
    except Exception as e:
        return f"Error: executing Python file: {e}"

