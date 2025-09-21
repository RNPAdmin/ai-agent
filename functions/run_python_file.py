import os
import subprocess
import sys

def run_python_file(working_directory, file_path, args=[]):
    wd_abs = os.path.abspath(working_directory)
    target_abs = os.path.abspath(os.path.join(wd_abs, file_path))

    try:

        if not (target_abs == wd_abs or target_abs.startswith(wd_abs + os.sep)):
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        if not (os.path.isfile(target_abs)):
            return f'Error: File "{file_path}" not found.'
        if not (target_abs.endswith(".py")):
            return f'Error: "{file_path}" is not a Python file.'
        
        res = subprocess.run([sys.executable, file_path, *args], cwd=working_directory, capture_output=True, text=True, timeout=30)
        stdout = res.stdout.strip()
        stderr = res.stderr.strip()  
        completed_process = f'STDOUT:{res.stdout}\nSTDERR:{res.stderr}'
        
        if not (stdout) and not (stderr):
            return "No output produced"     
        if res.returncode != 0:
            completed_process += f'\nProcess exited with code {res.returncode}'
        
        return completed_process
    
    except Exception as e:
        return f"Error: executing Python file: {e}"