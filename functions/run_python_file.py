import os
import subprocess

schema_run_python_file = {
    "type": "function",
    "function": {
        "name": "run_python_file",
        "description": "helps to execute python (.py) files with command line argument if any",
        "parameters": {
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "pyhton file path to run, relative to the working directory (default is the working directory itself)",
                },
                "args": {
                    "type": "list[string]",
                    "description": "command line argument needed by the python file if any, (by default if a function needs argument but we didnt assign it displays the help page)",
                },
            },
        },
    },
}


def run_python_file(
    working_directory: str, file_path: str, args: list[str] | None = None
) -> str:
    try:
        working_dir_abs = os.path.abspath(working_directory)
        full_path = os.path.abspath(os.path.join(working_dir_abs, file_path))

        is_inside_work = (
            os.path.commonpath([working_dir_abs, full_path]) == working_dir_abs
        )

        if not is_inside_work:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

        if not os.path.isfile(full_path):
            return f'Error: "{file_path}" does not exist or is not a regular file'

        if not file_path.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file'

        command = ["python3", full_path]

        if args:
            command.extend(args)

        result = subprocess.run(command, capture_output=True, text=True, timeout=30)
        result_stdout = result.stdout.strip()
        result_stderr = result.stderr.strip()

        if result.returncode != 0:
            return "Process exited with code X"
        if not (result_stderr or result_stdout):
            return "No output produced"

        ouput = ""
        if result_stdout:
            ouput += f"STDOUT: {result_stdout}"
        if result_stderr:
            ouput += f"\nSTDERR: {result_stderr}"

        return ouput

    except Exception as e:
        return f"Error: executing Python file: {e}"
