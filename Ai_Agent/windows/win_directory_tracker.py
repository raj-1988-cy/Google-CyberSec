import re
from windows.win_executor import fetch_win_home


def update_win_directory(cmd: str, current_dir: str) -> str:
    """
    Parse a Set-Location / cd / sl / Push-Location command and
    return the new working directory path on Windows.
    Only called when execution succeeded.
    """
    cmd = cmd.strip()
    lower = cmd.lower()

    # Detect cd / Set-Location / sl / Push-Location
    is_cd = (
        lower.startswith("cd ")
        or lower.startswith("set-location")
        or lower.startswith("sl ")
        or lower.startswith("push-location")
    )

    if not is_cd:
        return current_dir

    # Extract the path argument — handles both bare and -Path/-LiteralPath forms
    path = None

    # Named parameter: Set-Location -Path "C:\foo" or Set-Location -LiteralPath 'C:\foo'
    named = re.search(r"-(?:Literal)?Path\s+[\"']?([^\"'\s]+)[\"']?", cmd, re.IGNORECASE)
    if named:
        path = named.group(1)
    else:
        # Positional: cd C:\foo  or  sl "C:\foo"
        parts = cmd.split(None, 1)
        if len(parts) == 2:
            path = parts[1].strip().strip("'\"")

    if not path:
        return current_dir

    # Resolve special tokens
    if path in ("~", "$HOME", "$env:USERPROFILE"):
        return fetch_win_home()

    if path == "..":
        # Strip last component: C:\Users\foo\bar → C:\Users\foo
        parent = "\\".join(current_dir.rstrip("\\").split("\\")[:-1])
        return parent or current_dir

    if path == ".":
        return current_dir

    # Absolute path (starts with drive letter or UNC)
    if re.match(r"^[A-Za-z]:\\", path) or path.startswith("\\\\"):
        return path

    # Relative path
    return current_dir.rstrip("\\") + "\\" + path