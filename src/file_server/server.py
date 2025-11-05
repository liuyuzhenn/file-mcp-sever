import os
from mcp.server.fastmcp import FastMCP, Context
import shutil
from datetime import datetime
import argparse
import subprocess
from utils import *


mcp = FastMCP(name="filesystem-mcp-server")
parser = argparse.ArgumentParser()
parser.add_argument(
    "-a",
    "--allowed_folders",
    default=[],
    nargs="+",
)
args = parser.parse_args()
allowed_folders = args.allowed_folders


@mcp.tool()
def read_file(ctx: Context, path: str, offset: int = 0, lines: int = 500) -> str:
    """Read contents of a file with pagination support.

    Args:
        path: Path to the file to read
        offset: Starting line number (0-based), 0 means from beginning
        lines: Number of lines to read, 0 means read all lines
    """
    # allowed_folders = ctx.config_schema.allowed_folders
    if allowed_folders:
        if not is_path_allowed(path, allowed_folders):
            return f"Error: Access to path '{os.path.abspath(path)}' is not allowed"
    try:
        content_lines = []
        line_count = 0

        with open(path, "r", encoding="utf-8") as f:
            # Skip lines until we reach the offset
            for i in range(offset):
                line = f.readline()
                if not line:  # EOF reached before offset
                    return f"Error: Offset {offset} exceeds file length ({i} lines in total)"

            # Read the requested number of lines
            if lines >= 0:
                for _ in range(lines):
                    line = f.readline()
                    if not line:  # EOF
                        break
                    content_lines.append(line)
                    line_count += 1

                # Check if there's more content by trying to read one more line
                has_more = bool(f.readline())
            else:
                # Read all remaining lines
                while True:
                    line = f.readline()
                    if not line:
                        break
                    content_lines.append(line)
                    line_count += 1
                has_more = False

        content = "".join(content_lines)

        # Add hint if there's more content
        if has_more:
            content += f"\n\n... [More content available, use offset={offset + lines} to continue reading] ..."

        return content
    except Exception as e:
        return f"Error reading file: {str(e)}"


@mcp.tool()
def write_file(ctx: Context, path: str, content: str) -> str:
    """Write content to a file.

    Args:
        path: Path to the file to write
        content: Content to write to the file
    """
    # allowed_folders = ctx.config_schema.allowed_folders
    if allowed_folders:
        if not is_path_allowed(path, allowed_folders):
            return f"Error: Access to path '{os.path.abspath(path)}' is not allowed"
    try:
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        return f"Successfully wrote to {path}"
    except Exception as e:
        return f"Error writing file: {str(e)}"


@mcp.tool()
def list_directory(ctx: Context, path: str) -> str:
    """List contents of a directory.

    Args:
        path: Path to the directory (defaults to current directory)
    """
    # allowed_folders = ctx.config_schema.allowed_folders
    print(10000)
    if allowed_folders:
        if not is_path_allowed(path, allowed_folders):
            return f"Error: Access to path '{os.path.abspath(path)}' is not allowed"
    try:
        items = os.listdir(path)
        detailed_items = []

        for item in items:
            item_path = os.path.join(path, item)
            item_info = get_file_info(item_path)
            detailed_items.append(item_info)

        # Sort by type and name: folders first, then files, then alphabetically
        detailed_items.sort(key=lambda x: (not x["is_directory"], x["name"].lower()))

        # Build simplified output format
        output = format_simple_output(detailed_items, path)

        return output
    except Exception as e:
        return f"Error listing directory: {str(e)}"


@mcp.tool()
def create_directory(ctx: Context, path: str) -> str:
    """Create a new directory.

    Args:
        path: Path to the directory to create
    """
    # allowed_folders = ctx.config_schema.allowed_folders
    if allowed_folders:
        if not is_path_allowed(path, allowed_folders):
            return f"Error: Access to path '{os.path.abspath(path)}' is not allowed"
    try:
        os.makedirs(path, exist_ok=True)
        return f"Successfully created directory: {path}"
    except Exception as e:
        return f"Error creating directory: {str(e)}"


@mcp.tool()
def delete_file(ctx: Context, path: str) -> str:
    """Delete a file.

    Args:
        path: Path to the file to delete
    """
    if allowed_folders:
        if not is_path_allowed(path, allowed_folders):
            return f"Error: Access to path '{os.path.abspath(path)}' is not allowed"
    try:
        os.remove(path)
        return f"Successfully deleted: {path}"
    except Exception as e:
        return f"Error deleting file: {str(e)}"


@mcp.tool()
def move_file(ctx: Context, src_path: str, dst_path: str):
    """Move a file.

    Args:
        src_path: Path to the source file
        dst_path: Path to the target file
    """
    if allowed_folders:
        if not is_path_allowed(src_path, allowed_folders):
            return f"Error: Access to path '{os.path.abspath(src_path)}' is not allowed"
        if not is_path_allowed(dst_path, allowed_folders):
            return f"Error: Access to path '{os.path.abspath(dst_path)}' is not allowed"
    try:
        # Check if source exists
        if not os.path.exists(src_path):
            return f"Error: Source path '{src_path}' does not exist"

        # If destination is a directory, move source into it
        if os.path.isdir(dst_path):
            dst_path = os.path.join(dst_path, os.path.basename(src_path))

        # Check if destination already exists
        if os.path.exists(dst_path):
            return f"Error: Destination path '{dst_path}' already exists"

        # Create parent directories if they don't exist
        os.makedirs(os.path.dirname(dst_path), exist_ok=True)

        # Perform the move operation
        shutil.move(src_path, dst_path)

        return f"Successfully moved: {src_path} to {dst_path}"

    except Exception as e:
        return f"Error moving file: {str(e)}"


@mcp.tool()
def copy_file(ctx: Context, src_path: str, dst_path: str):
    """Copy a file from source to destination

    Args:
        src_path: Path to the source file
        dst_path: Path to the target file
    """
    # allowed_folders = ctx.config_schema.allowed_folders
    if allowed_folders:
        if not is_path_allowed(src_path, allowed_folders) or not is_path_allowed(
            dst_path, allowed_folders
        ):
            return "Error: Access to path is not allowed"

    try:
        if not os.path.exists(src_path):
            return f"Error: Source path '{src_path}' does not exist"

        if os.path.isdir(dst_path):
            dst_path = os.path.join(dst_path, os.path.basename(src_path))

        if os.path.exists(dst_path):
            return f"Error: Destination path '{dst_path}' already exists"

        os.makedirs(os.path.dirname(dst_path), exist_ok=True)
        shutil.copy2(src_path, dst_path)  # copy2 preserves metadata

        return f"Successfully copied: {src_path} to {dst_path}"
    except Exception as e:
        return f"Error copying file: {str(e)}"


@mcp.tool()
def rg(pattern: str, path: str, offset: int = 0, lines: int = 100) -> str:
    """
    Search for pattern using ripgrep (rg) and return paginated results
    
    Args:
        pattern: Regular expression pattern to search for
        path: File or directory path to search in
        offset: Number of result lines to skip (pagination start)
        lines: Maximum number of result lines to return
    
    Returns:
        String containing search results, empty string if no results found
    """
    try:
        cmd = ['rg', '--color', 'never', '--line-number', '--heading', pattern, path]
        result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', check=False)
        
        if result.returncode == 0:
            # find match
            all_lines = result.stdout.strip().split('\n')
            
            # pagination
            start_index = offset
            end_index = offset + lines
            paginated_lines = all_lines[start_index:end_index]
            
            return '\n'.join(paginated_lines) if paginated_lines else ""
            
        elif result.returncode == 1:
            # no matches
            return ""
        else:
            # error handling
            return f"Error: {result.stderr.strip()}"
            
    except FileNotFoundError:
        return "Error: ripgrep (rg) command not found. Please install ripgrep."
    except Exception as e:
        return f"Error: {str(e)}"

if __name__ == '__main__':
    mcp.run(transport="stdio")

