# File Management MCP Server

A Model Context Protocol (MCP) server that provides comprehensive file system management capabilities with built-in security controls.

## Overview

This MCP server implements a secure file management system with the following key features:

- **File Operations**: Read, write, create, delete, move, and copy files
- **Directory Management**: List directories and create new ones
- **Content Search**: Full-text search using ripgrep
- **Security Controls**: Path-based access restrictions
- **Pagination Support**: Efficient handling of large files



## Available Functions

| Function Name     | Description                                                                 |
|-------------------|-----------------------------------------------------------------------------|
| read_file         | Read contents of a file with pagination support.                            |
| write_file        | Write content to a file.                                                    |
| list_directory    | List contents of a directory.                                               |
| create_directory  | Create a new directory.                                                     |
| delete_file       | Delete a file.                                                              |
| move_file         | Move a file from source to destination.                                     |
| copy_file         | Copy a file from source to destination.                                     |
| rg                | Search for a pattern using ripgrep (rg) with pagination support.            |

## Security Control

Restrict operations to specified directories


## Configuration


```json
{
  "mcpServers": {
    "file-mcp-smith": {
      "command": "uv",
      "args": [
        "--directory",
        "path/to/file-mcp/src/file_server",
        "run",
        "server.py",
        "-a",
        "ALLOWED_FOLDER_1",
        "ALLOWED_FOLDER_2"
      ]
    }
  }
}
```

When configured, the server will only allow operations within the specified folders.

> README is Automatically generated
