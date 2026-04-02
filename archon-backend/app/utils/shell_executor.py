import subprocess

def run_command(command: list):
    """
    Executes a shell command safely.

    Args:
        command (list): Command split into list format

    Returns:
        dict: Contains stdout, stderr, returncode
    """

    try:
        result = subprocess.run(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )

        return {
            "success": result.returncode == 0,
            "stdout": result.stdout,
            "stderr": result.stderr
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }