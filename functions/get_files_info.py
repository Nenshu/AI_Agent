import os


def get_files_info(working_directory, directory="."):
    try:
        
        working_abs = os.path.abspath(working_directory)
        full_path = os.path.abspath(os.path.join(working_directory, directory))
        

        if not full_path.startswith(working_abs):
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
    
        if not os.path.isdir(full_path):
            return f'Error: "{directory}" is not a directory'



        lines = []
        for name in sorted(os.listdir(full_path)):

            if name.startswith(".") or name.startswith("__"):
                continue

            item_path = os.path.join(full_path, name)
            size = os.path.getsize(item_path)
            is_dir = os.path.isdir(item_path)
            lines.append(f"- {name}: file_size={size} bytes, is_dir={is_dir}")

        return "\n".join(lines)

    except Exception as e:
        return f"Error: {str(e)}"
