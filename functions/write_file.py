import os
from google.genai import types

schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Write content to a file in the specified directory, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="Directory to write content to, relative to the working directory."
            ),
        },
    ),
)

def write_file(working_directory, directory, content):
    wd_abs = os.path.abspath(working_directory)
    target_abs = os.path.abspath(os.path.join(wd_abs, directory))

    try:

        if not (target_abs == wd_abs or target_abs.startswith(wd_abs + os.sep)):
            return f'Error: Cannot write to "{directory}" as it is outside the permitted working directory'
        if not (os.path.exists(target_abs)):
            parent = os.path.dirname(target_abs)
            
            if not (os.path.exists(parent)):
                return os.makedirs(target_abs)
            
        with open(target_abs, "w") as f:
            f.write(content)

        return f'Successfully wrote to "{directory}" ({len(content)} characters written)'
    
    except Exception as e:
        return f"Error: {e}"
    