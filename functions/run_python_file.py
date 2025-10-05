import os
import subprocess
from google.genai import types

def run_python_file(working_directory, file_path, args=[]):
    abs_working_dir = os.path.abspath(working_directory)
    target_file = os.path.abspath(os.path.join(working_directory, file_path))
    if not target_file.startswith(abs_working_dir):
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
    if not os.path.exists(target_file):
        return f'Error: File "{file_path}" not found.'
    if not file_path.lower().endswith('.py'):
        return f'Error: "{file_path}" is not a Python file.'
    

    command = ['python', target_file] + args

    # ... existing code ...

    try:
        completed_process = subprocess.run(
            command,
            timeout=30,
            capture_output=True,
            cwd=abs_working_dir,
            text=True
        )
    except subprocess.TimeoutExpired as e:
        return f"Error: executing Python file: Timeout after 30 seconds"
    except Exception as e:
        return f"Error: executing Python file: {str(e)}"

    stdout = completed_process.stdout.strip()
    stderr = completed_process.stderr.strip()
    
    output_parts = []
    if stdout:
        output_parts.append(f"STDOUT:\n{stdout}")
    if stderr:
        output_parts.append(f"STDERR:\n{stderr}")
    
    if completed_process.returncode != 0:
        output_parts.append(f"Process exited with code {completed_process.returncode}")
    
    if not output_parts:
        return "No output produced."
    
    return "\n".join(output_parts)

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes a Python file from the working directory. Arguments are optional - you can run files without any arguments. Returns stdout, stderr, and exit code. Execution has a 30-second timeout.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path to the Python file to execute, relative to the working directory.",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                description="Optional list of command-line arguments to pass to the Python script. Can be omitted if no arguments are needed.",
                items=types.Schema(type=types.Type.STRING),
            ),
        },
        required=["file_path"],
    ),
)
 