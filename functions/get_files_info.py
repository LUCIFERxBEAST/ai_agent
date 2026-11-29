import os

# get_files_info function schema

schema_get_files_info = {
    "type": "function",
    "function": {
        "name": "get_files_info",
        "description": "Lists files in a specified directory relative to the working directory, providing file size and directory status",
        "parameters": {
            "type": "object",
            "properties": {
                "directory": {
                    "type": "string",
                    "description": "Directory path to list files from, relative to the working directory (default is the working directory itself)",
                },
            },
        },
    },
}


def get_files_info(working_directory: str, directory: str = ".") -> str:
    try:
        base_dir = os.path.abspath(working_directory)
        target_dir = os.path.normpath(os.path.join(base_dir, directory))

        valid_target_dir = os.path.commonpath([base_dir, target_dir]) == base_dir

        if not valid_target_dir:
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'

        if not os.path.isdir(target_dir):
            return f'Error: "{directory}" is not a directory'

        lines = []
        for item in os.listdir(target_dir):
            full_path = os.path.join(target_dir, item)
            item_size = os.path.getsize(full_path)
            isFolder = os.path.isdir(full_path)
            lines.append(f"{item}: file_size={item_size} bytes, is_dir={isFolder}")

        print("\n".join(lines))
        return f'Success: "{directory}" is within the working directory'

    except Exception as e:
        return f"Error: {e}"
