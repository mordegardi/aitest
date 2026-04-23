import os
import subprocess

from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes a Python file in the working directory. It has a 30 second timeout. It captures both stdout and stderr. It returns text output.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the Python file to execute, relative to the working directory",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                description="Optional arguments to pass to the Python file. Default is None",
                items=types.Schema(
                    type=types.Type.STRING,
                    description="Argument value",
                ),
            ),
        },
        required=["file_path"],
    ),
)


def run_python_file(working_directory, file_path, args=None):
    try:
        working_dir_abs = os.path.abspath(working_directory)

        target_filepath = os.path.normpath(os.path.join(working_dir_abs, file_path))

        valid_target_filepath = (
            os.path.commonpath([working_dir_abs, target_filepath]) == working_dir_abs
        )

        if not valid_target_filepath:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

        if not os.path.isfile(target_filepath):
            return f'Error: "{file_path}" does not exist or is not a regular file'

        if not target_filepath.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file'

        command = ["python3", target_filepath]

        if args:
            command.extend(args)

        process = subprocess.run(
            command,
            capture_output=True,
            text=True,
            cwd=os.path.dirname(target_filepath),
            timeout=30,
        )

        result_str = ""

        if process.returncode != 0:
            result_str += f"Process exited with code {process.returncode}"

        if len(process.stdout) == 0 and len(process.stderr) == 0:
            result_str += "No output produced"
        else:
            if len(process.stdout) != 0:
                result_str += f"STDOUT: {process.stdout.strip()}\n"
            if len(process.stderr) != 0:
                result_str += f"STDERR: {process.stderr.strip()}\n"

        return result_str

    except Exception as e:
        return f"Error: executing Python file: {e}"
