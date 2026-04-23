import os

from google.genai import types

schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Writes or overwrites content to a file. It makes sure the parent directories exist before writing.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the file to write or overwrite, relative to the working directory (default is the working directory itself)",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="Content to write or overwrite to the file",
            ),
        },
        required=["file_path", "content"],
    ),
)


def write_file(working_directory, file_path, content):
    try:
        working_dir_abs = os.path.abspath(working_directory)

        target_filepath = os.path.normpath(os.path.join(working_dir_abs, file_path))

        valid_target_filepath = (
            os.path.commonpath([working_dir_abs, target_filepath]) == working_dir_abs
        )

        if not valid_target_filepath:
            return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'

        if os.path.isdir(target_filepath):
            return f'Error: Cannot write to "{file_path}" as it is a directory'

        os.makedirs(os.path.dirname(target_filepath), exist_ok=True)

        with open(target_filepath, "w") as f:
            f.write(content)

            return f'Successfully wrote to "{target_filepath}" ({len(content)} characters written)'

    except Exception as e:
        return f"Error: {str(e)}"
