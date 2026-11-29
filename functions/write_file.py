import os

schema_write_file = {
    "type": "function",
    "function": {
        "name": "write_file",
        "description": "helps to write file's content",
        "parameters": {
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "file's path where we want to store the content, relative to the working directory (default is the working directory itself)",
                },
                "content": {
                    "type": "string",
                    "description": "this is the data to be stored inside the file",
                },
            },
        },
    },
}


def write_file(working_directory: str, file_path: str, content: str) -> str:
    try:
        working_dir_abs = os.path.abspath(working_directory)
        full_path = os.path.abspath(os.path.join(working_dir_abs, file_path))
        isInsideWork = (
            os.path.commonpath([working_dir_abs, full_path]) == working_dir_abs
        )
        if not isInsideWork:
            return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'
        if os.path.isdir(full_path):
            return f'Error: Cannot write to "{file_path}" as it is a directory'

        os.makedirs(os.path.dirname(full_path), exist_ok=True)

        with open(full_path, "w", encoding="utf-8") as file:
            file.write(content)

        return (
            f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
        )

    except Exception as e:
        return f"Error: {e}"
