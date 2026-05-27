# import winrm
# from .win_config import ENDPOINT, WIN_USER, WIN_PASS

# # ── Persistent session singleton ─────────────────────────────────────────────

# _session: winrm.Session | None = None


# def get_session() -> winrm.Session:
#     """
#     Return a live WinRM session, creating one if needed.
#     Called by main.py at startup and can be re-called to reconnect.
#     """
#     global _session

#     if _session is not None:
#         return _session

#     print(f"[WinRM] Connecting to {ENDPOINT} as {WIN_USER} ...")

#     session = winrm.Session(
#         ENDPOINT,
#         auth=(WIN_USER, WIN_PASS),
#         transport="basic",           # NTLM works without a domain cert
#         server_cert_validation="ignore",  # safe for HTTP (port 5985)
#     )

#     # Smoke-test: verify credentials work before handing back the session
#     r = session.run_cmd("whoami")
#     if r.status_code != 0:
#         raise ConnectionError(
#             f"[WinRM] Authentication failed (status {r.status_code}).\n"
#             f"Check WIN_HOST / WIN_USER / WIN_PASS in your .env file."
#         )

#     print("[WinRM] Connected. User:", r.std_out.decode(errors="replace").strip())
#     _session = session
#     return _session


# def run_ps(cmd: str, current_dir: str) -> tuple[str, bool]:
#     """
#     Execute a PowerShell command in the context of current_dir.
#     Returns (output: str, success: bool).
#     Called by main.py as:  output, success = run_ps(final_cmd, current_dir)
#     """
#     global _session

#     # Wrap in Set-Location so the command runs relative to current_dir
#     full = f"Set-Location -LiteralPath '{current_dir}'; {cmd}"

#     try:
#         session = get_session()
#         result = session.run_ps(full)

#         out = result.std_out.decode(errors="replace").strip()
#         err = result.std_err.decode(errors="replace").strip()

#         if result.status_code == 0:
#             return out or "(command completed, no output)", True
#         return err or out or f"Exited with code {result.status_code}", False

#     except Exception as e:
#         _session = None       # force reconnect next call
#         return f"WinRM error: {e}", False


# def fetch_win_home() -> str:
#     """
#     Ask the remote PowerShell shell for the user's home directory.
#     Falls back to a sensible default if the call fails.
#     Called by main.py and win_directory_tracker.py.
#     """
#     try:
#         session = get_session()
#         result = session.run_ps("$env:USERPROFILE")
#         out = result.std_out.decode(errors="replace").strip()
#         if result.status_code == 0 and out:
#             return out
#     except Exception:
#         pass

#     # Fallback
#     return f"C:\\Users\\{WIN_USER or 'Administrator'}"




# import winrm
# from windows.win_config import WIN_HOST, WIN_USER, WIN_PASS

# ENDPOINT = f"http://{WIN_HOST}:5985/wsman"

# _session: winrm.Session | None = None


# def get_session() -> winrm.Session:
#     global _session

#     if _session is not None:
#         return _session

#     print(f"[WinRM] Connecting to {ENDPOINT} as {WIN_USER} ...")

#     session = winrm.Session(
#         ENDPOINT,
#         auth=(WIN_USER, WIN_PASS),
#         transport="ntlm",
#         server_cert_validation="ignore",
#     )

#     r = session.run_cmd("whoami")
#     if r.status_code != 0:
#         raise ConnectionError("WinRM authentication failed")

#     print("[WinRM] Connected as:", r.std_out.decode().strip())
#     _session = session
#     return _session


# def run_ps(cmd: str, current_dir: str) -> tuple[str, bool]:
#     full = f"Set-Location '{current_dir}'; {cmd}"
#     try:
#         session = get_session()
#         r = session.run_ps(full)
#         if r.status_code == 0:
#             return r.std_out.decode().strip(), True
#         return r.std_err.decode().strip(), False
#     except Exception as e:
#         return str(e), False


# def fetch_win_home() -> str:
#     session = get_session()
#     r = session.run_ps("$env:USERPROFILE")
#     return r.std_out.decode().strip()



# """
# Local PowerShell executor using subprocess.

# No WinRM, no SSH, no network setup needed.
# Runs PowerShell commands directly on the current Windows machine.

# Requirements: none (uses Python stdlib only)
# PowerShell must be available at: pwsh  (PS 7+)  or  powershell  (PS 5)
# """

# import subprocess
# import shutil
# from windows.win_config import WIN_DEFAULT_DIR

# _session = None  # not used for local, kept for API compatibility


# def _find_powershell() -> str:
#     """
#     Return the path to the best available PowerShell binary.
#     Prefers pwsh (PowerShell 7+) over the legacy powershell.exe (5.x).
#     """
#     if shutil.which("pwsh"):
#         return "pwsh"
#     if shutil.which("powershell"):
#         return "powershell"
#     raise EnvironmentError(
#         "[FATAL] No PowerShell binary found.\n"
#         "Install PowerShell 7: https://aka.ms/install-powershell"
#     )


# PS_BIN = _find_powershell()


# def get_session():
#     """Compatibility stub — no session needed for local execution."""
#     return True


# def run_ps(cmd: str, current_dir: str = WIN_DEFAULT_DIR) -> tuple[str, bool]:
#     """
#     Execute a PowerShell command on the local machine scoped to current_dir.
#     Returns (output: str, success: bool).
#     """
#     # Escape single quotes inside the path
#     safe_dir = current_dir.replace("'", "''")

#     # Wrap: set location first, then run the user's command
#     full_script = f"Set-Location -LiteralPath '{safe_dir}' -ErrorAction Stop\n{cmd}"

#     try:
#         result = subprocess.run(
#             [
#                 PS_BIN,
#                 "-NoProfile",           # skip profile scripts for speed
#                 "-NonInteractive",      # no prompts
#                 "-ExecutionPolicy", "Bypass",   # run without policy restrictions
#                 "-Command", full_script,
#             ],
#             capture_output=True,
#             text=True,
#             timeout=30,
#         )

#         out  = result.stdout.strip()
#         err  = result.stderr.strip()
#         code = result.returncode

#         if code == 0:
#             return out or "(command completed, no output)", True
#         return err or out or f"Exited with code {code}", False

#     except subprocess.TimeoutExpired:
#         return "Command timed out after 30 seconds.", False
#     except FileNotFoundError:
#         return f"PowerShell binary '{PS_BIN}' not found.", False
#     except Exception as e:
#         return f"Execution error: {e}", False


# def fetch_win_home() -> str:
#     """Get the current user's home directory from PowerShell."""
#     try:
#         out, ok = run_ps("$env:USERPROFILE", current_dir="C:\\")
#         if ok and "\\" in out:
#             return out.strip()
#     except Exception:
#         pass
#     return WIN_DEFAULT_DIR




"""
Local PowerShell executor using subprocess.

No WinRM, no SSH, no network setup needed.
Runs PowerShell commands directly on the current Windows machine.

Requirements: none (uses Python stdlib only)
PowerShell must be available at: pwsh  (PS 7+)  or  powershell  (PS 5)
"""

import subprocess
import shutil
from windows.win_config import WIN_DEFAULT_DIR

_session = None  # not used for local, kept for API compatibility


def _find_powershell() -> str:
    """
    Return the path to the best available PowerShell binary.
    Prefers pwsh (PowerShell 7+) over the legacy powershell.exe (5.x).
    """
    if shutil.which("pwsh"):
        return "pwsh"
    if shutil.which("powershell"):
        return "powershell"
    raise EnvironmentError(
        "[FATAL] No PowerShell binary found.\n"
        "Install PowerShell 7: https://aka.ms/install-powershell"
    )


PS_BIN = _find_powershell()


def get_session():
    """Compatibility stub — no session needed for local execution."""
    return True


def run_ps(cmd: str, current_dir: str = WIN_DEFAULT_DIR) -> tuple[str, bool]:
    """
    Execute a PowerShell command on the local machine scoped to current_dir.
    Returns (output: str, success: bool).
    """
    safe_dir   = current_dir.replace("'", "''")
    full_script = f"Set-Location -LiteralPath '{safe_dir}' -ErrorAction Stop\n{cmd}"

    try:
        result = subprocess.run(
            [
                PS_BIN,
                "-NoProfile",
                "-NonInteractive",
                "-ExecutionPolicy", "Bypass",
                "-Command", full_script,
            ],
            capture_output=True,
            text=True,
            timeout=30,
        )

        out  = result.stdout.strip()
        err  = result.stderr.strip()
        code = result.returncode

        if code == 0:
            return out or "(command completed, no output)", True
        return err or out or f"Exited with code {code}", False

    except subprocess.TimeoutExpired:
        return "Command timed out after 30 seconds.", False
    except FileNotFoundError:
        return f"PowerShell binary '{PS_BIN}' not found.", False
    except Exception as e:
        return f"Execution error: {e}", False


def fetch_win_home() -> str:
    """Get the current user's home directory from PowerShell."""
    try:
        out, ok = run_ps("$env:USERPROFILE", current_dir="C:\\")
        if ok and "\\" in out:
            return out.strip()
    except Exception:
        pass
    return WIN_DEFAULT_DIR


def print_shell_info() -> None:
    """
    Run at startup to confirm exactly which shell, version, user,
    and machine the agent is connected to.
    Prints a clear diagnostic banner.
    """
    # Single script that collects all info in one subprocess call
    probe = """
$shell   = if ($PSVersionTable) { "PowerShell $($PSVersionTable.PSVersion)" } else { "Unknown" }
$edition = if ($PSVersionTable.PSEdition) { $PSVersionTable.PSEdition } else { "Desktop" }
$binary  = (Get-Process -Id $PID).Path
$user    = [System.Security.Principal.WindowsIdentity]::GetCurrent().Name
$machine = $env:COMPUTERNAME
$os      = (Get-CimInstance Win32_OperatingSystem).Caption
$cwd     = (Get-Location).Path
$isAdmin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)

Write-Output "SHELL   : $shell ($edition)"
Write-Output "BINARY  : $binary"
Write-Output "USER    : $user"
Write-Output "MACHINE : $machine"
Write-Output "OS      : $os"
Write-Output "CWD     : $cwd"
Write-Output "ADMIN   : $isAdmin"
""".strip()

    try:
        result = subprocess.run(
            [PS_BIN, "-NoProfile", "-NonInteractive",
             "-ExecutionPolicy", "Bypass", "-Command", probe],
            capture_output=True, text=True, timeout=10,
        )
        output = result.stdout.strip()
        err    = result.stderr.strip()

        print("\n" + "─" * 50)
        print("  Shell connection info")
        print("─" * 50)

        if result.returncode == 0 and output:
            for line in output.splitlines():
                print(f"  {line}")
        else:
            # Fallback: at minimum show binary and return code
            print(f"  BINARY  : {PS_BIN}")
            print(f"  STATUS  : probe exited {result.returncode}")
            if err:
                print(f"  ERROR   : {err[:120]}")

        print("─" * 50 + "\n")

    except subprocess.TimeoutExpired:
        print(f"[WARN] Shell probe timed out — using {PS_BIN}")
    except Exception as e:
        print(f"[WARN] Shell probe failed: {e} — using {PS_BIN}")