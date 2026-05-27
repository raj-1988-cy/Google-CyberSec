import re

# PowerShell cmdlets and aliases that are destructive or dangerous
BLOCKED_CMDLETS = {
    # Deletion
    "remove-item", "ri", "rm", "del", "erase", "rd", "rmdir",
    # Format / wipe
    "format-volume", "clear-disk", "initialize-disk",
    # Process termination
    "stop-process", "kill", "stop-service",
    # System control
    "restart-computer", "stop-computer", "shutdown",
    # Permission changes
    "set-acl",
    # Registry deletion
    "remove-itemproperty", "remove-item",  # when targeting HKLM/HKCU
    # Network exfiltration patterns handled separately
    "invoke-webrequest", "invoke-expression", "iex",
    "start-bitstransfer",
}

# Patterns that indicate code injection / download-and-execute
INJECTION_PATTERNS = [
    r"invoke-expression",
    r"\biex\b",
    r"invoke-webrequest.*\|\s*invoke",
    r"downloadstring\s*\(",
    r"net\.webclient",
    r"\|\s*iex",
    r"\|\s*invoke-expression",
    r"start-process.*cmd",
    r"bypass",          # -ExecutionPolicy Bypass
]

# Shell metacharacters dangerous in PowerShell context
DANGEROUS_CHARS = set("&`")


def is_safe(cmd: str) -> tuple[bool, str]:
    """
    Returns (safe: bool, reason: str).
    Checks:
      1. No injection patterns
      2. No dangerous characters used for chaining
      3. First cmdlet/command is not in the blocked list
    """
    lower = cmd.lower().strip()

    # 1. Injection pattern check
    for pattern in INJECTION_PATTERNS:
        if re.search(pattern, lower):
            return False, f"Injection pattern detected: '{pattern}'"

    # 2. Dangerous character check (allow ; only for benign chaining — blocked via cmdlet check)
    for ch in DANGEROUS_CHARS:
        if ch in cmd:
            return False, f"Dangerous character '{ch}' detected"

    # 3. Extract first token (handles full cmdlet names and aliases)
    tokens = lower.split()
    if not tokens:
        return False, "Empty command"

    first = tokens[0].lstrip("-")   # strip leading dash e.g. -Command
    if first in BLOCKED_CMDLETS:
        return False, f"Blocked cmdlet/alias: '{tokens[0]}'"

    return True, "ok"