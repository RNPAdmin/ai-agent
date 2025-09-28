import os
from google.genai import types

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in the specified directory along with their sizes, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="Directory to list from, relative to the working directory."
            ),
        },
    ),
)

def get_files_info(working_directory, directory="."):
    wd_abs = os.path.abspath(working_directory)
    target_abs = os.path.abspath(os.path.join(wd_abs, directory))


    if not (target_abs == wd_abs or target_abs.startswith(wd_abs + os.sep)):
        return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
    if not os.path.isdir(target_abs):
        return f'Error: "{directory}" is not a directory'
    
    try:
        result = []
        for name in os.listdir(target_abs):
            
            entry_path = os.path.join(target_abs, name)
            is_dir = os.path.isdir(entry_path)
            size = os.path.getsize(entry_path)
            result.append(f"- {name}: file_size={size} bytes, is_dir={is_dir}")

    except Exception as e:
        return f"Error: {e}"
    
    return "\n".join(result)

