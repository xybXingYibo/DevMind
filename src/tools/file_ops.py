"""File system tools — read, write, list, and search files."""

import os
from pathlib import Path


def read_file(path: str, start_line: int = 1, end_line: int = -1) -> str:
    """Read contents of a file at the given path.

    Args:
        path: Path to the file (relative or absolute).
        start_line: First line to read (1-indexed). Defaults to 1.
        end_line: Last line to read (1-indexed, inclusive). -1 means read to end.
    """
    filepath = Path(path)
    if not filepath.exists():
        return f"Error: file not found: {path}"
    if filepath.is_dir():
        return f"Error: path is a directory: {path}"

    try:
        with open(filepath, encoding="utf-8") as f:
            lines = f.readlines()
    except Exception as e:
        return f"Error reading file: {e}"

    total_lines = len(lines)
    start = max(0, start_line - 1)
    end = total_lines if end_line == -1 else end_line
    selected = lines[start:end]

    result = []
    for i, line in enumerate(selected, start=start + 1):
        result.append(f"{i:4d}| {line.rstrip()}")

    output = "\n".join(result)
    if end < total_lines:
        output += f"\n... [{total_lines - end} more lines]"
    return output


def write_file(path: str, content: str) -> str:
    """Write content to a file, creating it if it doesn't exist.

    Args:
        path: Path to the file (relative or absolute).
        content: The content to write to the file.
    """
    filepath = Path(path)
    try:
        filepath.parent.mkdir(parents=True, exist_ok=True)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        return f"Successfully wrote {len(content)} bytes to {path}"
    except Exception as e:
        return f"Error writing file: {e}"


def list_directory(path: str = ".") -> str:
    """List contents of a directory.

    Args:
        path: Path to the directory. Defaults to current directory.
    """
    dirpath = Path(path)
    if not dirpath.exists():
        return f"Error: directory not found: {path}"
    if not dirpath.is_dir():
        return f"Error: not a directory: {path}"

    items = []
    try:
        for entry in sorted(dirpath.iterdir()):
            prefix = "📁" if entry.is_dir() else "📄"
            name = entry.name
            try:
                size = entry.stat().st_size if entry.is_file() else 0
                size_str = f" ({size:,} bytes)" if entry.is_file() else ""
            except OSError:
                size_str = ""
            items.append(f"  {prefix} {name}{size_str}")
    except PermissionError:
        return f"Error: permission denied: {path}"

    return f"Contents of {path}:\n" + "\n".join(items) if items else f"{path} is empty."


def search_content(directory: str, pattern: str, file_pattern: str = "*.py") -> str:
    """Search for a text pattern in files within a directory.

    Args:
        directory: Directory to search in.
        pattern: Text to search for (case-insensitive).
        file_pattern: Glob pattern for files to search. Defaults to '*.py'.
    """
    dirpath = Path(directory)
    if not dirpath.exists():
        return f"Error: directory not found: {directory}"

    results = []
    try:
        for filepath in dirpath.rglob(file_pattern):
            if filepath.is_dir():
                continue
            try:
                with open(filepath, encoding="utf-8") as f:
                    for i, line in enumerate(f, 1):
                        if pattern.lower() in line.lower():
                            results.append(f"  {filepath}:{i}: {line.strip()[:120]}")
            except Exception:
                continue
    except Exception as e:
        return f"Error searching: {e}"

    if not results:
        return f"No matches for '{pattern}' in {directory}/{file_pattern}"

    output = f"Found {len(results)} matches for '{pattern}':\n"
    if len(results) > 50:
        results = results[:50]
        output += "\n".join(results) + f"\n... [{len(results) - 50} more results]"
    else:
        output += "\n".join(results)
    return output
