from datetime import datetime
import os


def get_file_info(file_path: str) -> dict:
    """Get simplified information for file or directory"""
    try:
        stat_info = os.stat(file_path)
        name = os.path.basename(file_path)
        is_directory = os.path.isdir(file_path)

        info = {
            "name": name,
            "is_directory": is_directory,
            "size": stat_info.st_size,
            "modified_time": datetime.fromtimestamp(stat_info.st_mtime),
        }

        return info

    except Exception as e:
        return {
            "name": os.path.basename(file_path),
            "is_directory": False,
            "size": 0,
            "modified_time": datetime.now(),
            "error": str(e),
        }


def format_simple_output(items: list, path: str) -> str:
    """Format output in simplified style"""
    output_lines = []

    # Add directory header
    output_lines.append(f"Directory: {os.path.abspath(path)}")
    output_lines.append("")

    # Output table header
    output_lines.append(f"{'Type':<6} {'Modified':<16} {'Size':<10} Name")
    output_lines.append("-" * 60)

    # Output information for each item
    for item in items:
        type_str = "<DIR>" if item["is_directory"] else "<FILE>"
        time_str = item["modified_time"].strftime("%Y-%m-%d %H:%M")
        size_str = format_size(item["size"]) if not item["is_directory"] else ""

        line = f"{type_str:<6} {time_str:<16} {size_str:<10} {item['name']}"
        output_lines.append(line)

    # Add summary information
    dir_count = sum(1 for item in items if item["is_directory"])
    file_count = len(items) - dir_count

    output_lines.append("-" * 60)
    output_lines.append(f"Total: {dir_count} directories, {file_count} files")

    return "\n".join(output_lines)


def format_size(size: int) -> str:
    """Format size in human-readable format"""
    if size == 0:
        return "0 B"

    units = ["B", "KB", "MB", "GB", "TB"]
    i = 0
    size_float = float(size)

    while size_float >= 1024 and i < len(units) - 1:
        size_float /= 1024
        i += 1

    if i == 0:
        return f"{size_float:.0f} {units[i]}"
    else:
        return f"{size_float:.1f} {units[i]}"


def is_path_allowed(path: str, allowed_folders: list[str]) -> bool:
    """Check if the given path is within allowed folders"""
    abs_path = os.path.abspath(path)
    for allowed_folder in allowed_folders:
        allowed_abs = os.path.abspath(allowed_folder)
        # Check if the path is within the allowed folder
        if abs_path.startswith(allowed_abs + os.sep) or abs_path == allowed_abs:
            return True
    return False

    """Create and return a FastMCP server instance with filesystem tools."""
