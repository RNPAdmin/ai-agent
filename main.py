import sys
import os
from google import genai
from google.genai import types
from functions.get_files_info import get_files_info, schema_get_files_info
from functions.get_file_content import get_file_content, schema_get_file_content
from functions.run_python_file import run_python_file, schema_run_python_file
from functions.write_file import schema_write_file, write_file
from dotenv import load_dotenv

def main():
    load_dotenv()

    verbose = "--verbose" in sys.argv
    args = []
    for arg in sys.argv[1:]:
        if not arg.startswith("--"):
            args.append(arg)

    if not args:
        print("AI Code Assistant")
        print('\nUsage: python main.py "your prompt here" [--verbose]')
        print('Example: python main.py "How do I build a calculator app?"')
        sys.exit(1)

    api_key = os.environ.get("GEMINI_API_KEY")
    client = genai.Client(api_key=api_key)

    user_prompt = " ".join(args)

    if verbose:
        print(f"User prompt: {user_prompt}\n")

    messages = [
        types.Content(role="user", parts=[types.Part(text=user_prompt)]),
    ]

    generate_content(client, messages, verbose)

def call_function(function_call_part, verbose=False):
    if verbose:
        print(f"Calling function: {function_call_part.name}({function_call_part.args})")
    else:
        print(f" - Calling function: {function_call_part.name}")

    name_to_function = {
        "get_files_info": get_files_info,
        "get_file_content": get_file_content,
        "run_python_file": run_python_file,
        "write_file": write_file,
    }

    function_name = function_call_part.name
    args = dict(function_call_part.args)
    args.setdefault("working_directory", "./calculator")

    func = name_to_function.get(function_name)
    if func is None:
        return {"error": f"Unknown function: {function_name}"}

    function_result = func(**args)
    return {"result": function_result}

def generate_content(client, messages, verbose):
    try:
        for gc in range(20):
            system_prompt = """
            You are a helpful AI coding agent.

            When a user asks a question or makes a request, make a function call plan. You can perform the following operations:

            - List files and directories
            - Read file contents
            - Execute Python files with optional arguments
            - Write or overwrite files

            All paths you provide should be relative to the working directory. You do not need to specify the working directory in your function calls as it is automatically injected for security reasons.
            """

            available_functions = types.Tool(
                function_declarations=[
                    schema_get_files_info,
                    schema_get_file_content,
                    schema_run_python_file,
                    schema_write_file
                ]
            )

            response = client.models.generate_content(
                model="gemini-2.0-flash-001",
                contents=messages,
                config=types.GenerateContentConfig(tools=[available_functions], system_instruction=system_prompt),
            )

            function_call_made = False
            for candidate in response.candidates:
                messages.append(candidate.content)
                for part in candidate.content.parts:
                    if getattr(part, "function_call", None):
                        fc = part.function_call
                        response_dict = call_function(fc, verbose)
                        messages.append(
                            types.Content(
                                role="user",
                                parts=[
                                    types.Part.from_function_response(name=fc.name, response=response_dict)
                                ]
                            )
                        )
                        function_call_made = True

            if verbose:
                print("Prompt tokens:", response.usage_metadata.prompt_token_count)
                print("Response tokens:", response.usage_metadata.candidates_token_count)
            # Print and break if no function calls and any candidate has non-empty text part
            if not function_call_made:
                final_text = []
                for cand in response.candidates:
                    for p in cand.content.parts:
                        if getattr(p, "text", None):
                            final_text.append(p.text)
                if final_text:
                    print("Final response:")
                    print("\n".join(final_text).strip())
                    break
    except Exception as e:
        print(f"Error during content generation: {e}")


if __name__ == "__main__":
    main()
