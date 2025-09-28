import os
from functions.config import MAX_CHARS
from google.genai import types

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Read the contents of a file in the specified directory, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="Directory to read content from, relative to the working directory."
            ),
        },
    ),
)

def get_file_content(working_directory, directory):
    wd_abs = os.path.abspath(working_directory)
    target_abs = os.path.abspath(os.path.join(wd_abs, directory))

    try:

        if not (target_abs == wd_abs or target_abs.startswith(wd_abs + os.sep)):
            return f'Error: Cannot read "{directory}" as it is outside the permitted working directory'
        if not (os.path.isfile(target_abs)):
            return f'Error: File not found or is not a regular file: "{directory}"'

        with open(target_abs, "r") as f:
            file_content_string = f.read(MAX_CHARS)
        
        if len(file_content_string) == MAX_CHARS:
            file_content_string += f'[...File "{directory}" truncated at {MAX_CHARS} characters]'

        return file_content_string
    
    except Exception as e:
        return f"Error: {e}"
