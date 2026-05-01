"""Shell execution tool — run commands with output capture."""

import subprocess
import time


def run_command(command: str, timeout: int = 30) -> str:
    """Execute a shell command and return its output.

    Args:
        command: The shell command to execute.
        timeout: Maximum execution time in seconds. Defaults to 30.
    """
    try:
        start = time.time()
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=timeout,
            cwd="/home/xingyibo/Documents/Temp_Files/DevMind",
        )
        elapsed = time.time() - start

        output = ""
        if result.stdout:
            output += result.stdout.rstrip()
        if result.stderr:
            if output:
                output += "\n"
            output += f"[stderr]\n{result.stderr.rstrip()}"

        if not output:
            output = f"Command completed with exit code {result.returncode} (no output)"

        return f"Command: {command}\nExit code: {result.returncode}\nTime: {elapsed:.2f}s\n\n{output}"
    except subprocess.TimeoutExpired:
        return f"Error: command timed out after {timeout}s"
    except Exception as e:
        return f"Error executing command: {e}"
