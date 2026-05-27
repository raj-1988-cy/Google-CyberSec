# import re

# # Static predefined tasks — keyword → PowerShell command
# WIN_TASKS: dict[str, dict] = {
#     "list_files": {
#         "keywords": ["list files", "show files", "dir", "ls"],
#         "command": "Get-ChildItem | Format-Table Name, Length, LastWriteTime -AutoSize",
#     },
#     "disk_space": {
#         "keywords": ["disk space", "drive space", "storage", "df"],
#         "command": "Get-PSDrive -PSProvider FileSystem | Format-Table Name, Used, Free -AutoSize",
#     },
#     "running_processes": {
#         "keywords": ["running processes", "show processes", "ps", "task list"],
#         "command": "Get-Process | Sort-Object CPU -Descending | Select-Object -First 20 | Format-Table Name, Id, CPU, WorkingSet -AutoSize",
#     },
#     "memory_usage": {
#         "keywords": ["memory", "ram", "free memory", "memory usage"],
#         "command": (
#             "$os = Get-CimInstance Win32_OperatingSystem; "
#             "Write-Host ('Total: ' + [math]::Round($os.TotalVisibleMemorySize/1MB, 2) + ' GB  "
#             "Free: ' + [math]::Round($os.FreePhysicalMemory/1MB, 2) + ' GB')"
#         ),
#     },
#     "cpu_info": {
#         "keywords": ["cpu info", "processor info", "cpu usage"],
#         "command": "Get-CimInstance Win32_Processor | Select-Object Name, NumberOfCores, LoadPercentage | Format-List",
#     },
#     "uptime": {
#         "keywords": ["uptime", "how long running", "boot time", "last boot"],
#         "command": "(Get-Date) - (gcim Win32_OperatingSystem).LastBootUpTime | Select-Object Days, Hours, Minutes | Format-List",
#     },
#     "network_interfaces": {
#         "keywords": ["network", "ip address", "ipconfig", "interfaces"],
#         "command": "Get-NetIPAddress | Where-Object AddressFamily -eq 'IPv4' | Format-Table InterfaceAlias, IPAddress, PrefixLength -AutoSize",
#     },
#     "open_ports": {
#         "keywords": ["open ports", "listening ports", "netstat", "ports"],
#         "command": "Get-NetTCPConnection -State Listen | Sort-Object LocalPort | Format-Table LocalAddress, LocalPort, OwningProcess -AutoSize",
#     },
#     "services": {
#         "keywords": ["services", "running services", "show services"],
#         "command": "Get-Service | Where-Object Status -eq 'Running' | Sort-Object DisplayName | Format-Table DisplayName, Status -AutoSize",
#     },
#     "os_info": {
#         "keywords": ["os info", "windows version", "system info", "os version"],
#         "command": "Get-CimInstance Win32_OperatingSystem | Select-Object Caption, Version, OSArchitecture, BuildNumber | Format-List",
#     },
#     "environment_vars": {
#         "keywords": ["environment variables", "env vars", "printenv"],
#         "command": "Get-ChildItem Env: | Sort-Object Name | Format-Table Name, Value -AutoSize",
#     },
#     "whoami": {
#         "keywords": ["who am i", "whoami", "current user", "logged in user"],
#         "command": "whoami /all",
#     },
# }

# # Patterns to detect "create file" intent and extract filename
# _CREATE_FILE_PATTERNS = [
#     r"create\s+(?:a\s+)?(?:new\s+)?file\s+(?:name[d]?\s+(?:as\s+)?)?([^\s]+)",
#     r"make\s+(?:a\s+)?(?:new\s+)?file\s+(?:called\s+|named\s+)?([^\s]+)",
#     r"new\s+file\s+(?:called\s+|named\s+)?([^\s]+)",
#     r"touch\s+([^\s]+)",
# ]

# # Patterns to detect "create directory" intent
# _CREATE_DIR_PATTERNS = [
#     r"create\s+(?:a\s+)?(?:new\s+)?(?:dir(?:ectory)?|folder)\s+(?:called\s+|named\s+)?([^\s]+)",
#     r"make\s+(?:a\s+)?(?:new\s+)?(?:dir(?:ectory)?|folder)\s+(?:called\s+|named\s+)?([^\s]+)",
#     r"mkdir\s+([^\s]+)",
#     r"new\s+(?:dir(?:ectory)?|folder)\s+(?:called\s+|named\s+)?([^\s]+)",
# ]


# def _safe_name(name: str) -> bool:
#     """Reject names with path separators or shell-dangerous characters."""
#     return bool(name) and not any(c in name for c in '/&|;`$()"\'')


# def _extract_name(user_input: str, patterns: list[str]) -> str | None:
#     for pattern in patterns:
#         match = re.search(pattern, user_input, re.IGNORECASE)
#         if match:
#             name = match.group(1).strip().strip("'\"")
#             if _safe_name(name):
#                 return name
#     return None


# def detect_win_task(user_input: str) -> str | None:
#     """
#     Return a hardcoded PowerShell command if the input matches a known task.
#     Handles dynamic file/folder creation and static keyword tasks.
#     """
#     lower = user_input.lower()

#     # Dynamic: create file
#     if any(kw in lower for kw in ["create file", "make file", "new file", "touch "]):
#         name = _extract_name(user_input, _CREATE_FILE_PATTERNS)
#         if name:
#             return f"New-Item -ItemType File -Name '{name}'"

#     # Dynamic: create directory / folder
#     if any(kw in lower for kw in ["create dir", "make dir", "new dir", "create folder",
#                                     "make folder", "new folder", "mkdir "]):
#         name = _extract_name(user_input, _CREATE_DIR_PATTERNS)
#         if name:
#             return f"New-Item -ItemType Directory -Name '{name}'"

#     # Static keyword tasks
#     for task in WIN_TASKS.values():
#         for keyword in task["keywords"]:
#             if keyword in lower:
#                 return task["command"]

#     return None



import re

# Static predefined tasks — keyword → PowerShell command
WIN_TASKS: dict[str, dict] = {
    "list_files": {
        "keywords": ["list files", "show files", "dir", "ls"],
        "command": "Get-ChildItem | Format-Table Name, Length, LastWriteTime -AutoSize",
    },
    "disk_space": {
        "keywords": ["disk space", "drive space", "storage", "df"],
        "command": "Get-PSDrive -PSProvider FileSystem | Format-Table Name, Used, Free -AutoSize",
    },
    "running_processes": {
        "keywords": ["running processes", "show processes", "ps", "task list"],
        "command": "Get-Process | Sort-Object CPU -Descending | Select-Object -First 20 | Format-Table Name, Id, CPU, WorkingSet -AutoSize",
    },
    "memory_usage": {
        "keywords": ["memory", "ram", "free memory", "memory usage"],
        "command": (
            "$os = Get-CimInstance Win32_OperatingSystem; "
            "Write-Host ('Total: ' + [math]::Round($os.TotalVisibleMemorySize/1MB,2) + ' GB  "
            "Free: ' + [math]::Round($os.FreePhysicalMemory/1MB,2) + ' GB')"
        ),
    },
    "cpu_info": {
        "keywords": ["cpu info", "processor info", "cpu usage"],
        "command": "Get-CimInstance Win32_Processor | Select-Object Name, NumberOfCores, LoadPercentage | Format-List",
    },
    "uptime": {
        "keywords": ["uptime", "how long running", "boot time", "last boot"],
        "command": "(Get-Date) - (gcim Win32_OperatingSystem).LastBootUpTime | Select-Object Days, Hours, Minutes | Format-List",
    },
    "network_interfaces": {
        "keywords": ["network", "ip address", "ipconfig", "interfaces"],
        "command": "Get-NetIPAddress | Where-Object AddressFamily -eq 'IPv4' | Format-Table InterfaceAlias, IPAddress, PrefixLength -AutoSize",
    },
    "open_ports": {
        "keywords": ["open ports", "listening ports", "netstat", "ports"],
        "command": "Get-NetTCPConnection -State Listen | Sort-Object LocalPort | Format-Table LocalAddress, LocalPort, OwningProcess -AutoSize",
    },
    "services": {
        "keywords": ["services", "running services", "show services"],
        "command": "Get-Service | Where-Object Status -eq 'Running' | Sort-Object DisplayName | Format-Table DisplayName, Status -AutoSize",
    },
    "os_info": {
        "keywords": ["os info", "windows version", "system info", "os version"],
        "command": "Get-CimInstance Win32_OperatingSystem | Select-Object Caption, Version, OSArchitecture, BuildNumber | Format-List",
    },
    "environment_vars": {
        "keywords": ["environment variables", "env vars", "printenv"],
        "command": "Get-ChildItem Env: | Sort-Object Name | Format-Table Name, Value -AutoSize",
    },
    "whoami": {
        "keywords": ["who am i", "whoami", "current user", "logged in user"],
        "command": "whoami /all",
    },

    # ── Shell / connection diagnostics ───────────────────────────────────────
    "shell_info": {
        "keywords": [
            "shell info", "check shell", "which shell", "what shell",
            "powershell version", "ps version", "show shell",
            "connection info", "check connection", "am i in powershell",
            "check powershell",
        ],
        "command": (
            "Write-Host '--- Shell Info ---'; "
            "$PSVersionTable | Format-List; "
            "Write-Host ('Binary : ' + (Get-Process -Id $PID).Path); "
            "Write-Host ('User   : ' + [System.Security.Principal.WindowsIdentity]::GetCurrent().Name); "
            "Write-Host ('Machine: ' + $env:COMPUTERNAME)"
        ),
    },
    "find_pwsh": {
        "keywords": [
            "where pwsh", "where.exe pwsh", "find pwsh", "which pwsh",
            "where powershell", "where.exe powershell", "find powershell",
            "is pwsh installed", "ps7", "powershell 7",
        ],
        "command": (
            "$p7 = Get-Command pwsh -ErrorAction SilentlyContinue; "
            "$p5 = Get-Command powershell -ErrorAction SilentlyContinue; "
            "if ($p7) { Write-Host ('pwsh (PS7+) : ' + $p7.Source) } "
            "else { Write-Host 'pwsh (PS7+) : NOT FOUND' }; "
            "if ($p5) { Write-Host ('powershell  : ' + $p5.Source) } "
            "else { Write-Host 'powershell  : NOT FOUND' }"
        ),
    },
    "current_dir": {
        "keywords": ["current dir", "current directory", "pwd", "where am i"],
        "command": "(Get-Location).Path",
    },
    "python_version": {
        "keywords": ["python version", "check python", "which python"],
        "command": (
            "$py = Get-Command python -ErrorAction SilentlyContinue; "
            "if ($py) { python --version; Write-Host ('Path: ' + $py.Source) } "
            "else { Write-Host 'Python not found on PATH' }"
        ),
    },
}

# ── Patterns for dynamic tasks ────────────────────────────────────────────────

_CREATE_FILE_PATTERNS = [
    r"create\s+(?:a\s+)?(?:new\s+)?file\s+(?:name[d]?\s+(?:as\s+)?)?([^\s]+)",
    r"make\s+(?:a\s+)?(?:new\s+)?file\s+(?:called\s+|named\s+)?([^\s]+)",
    r"new\s+file\s+(?:called\s+|named\s+)?([^\s]+)",
    r"touch\s+([^\s]+)",
]

_CREATE_DIR_PATTERNS = [
    r"create\s+(?:a\s+)?(?:new\s+)?(?:dir(?:ectory)?|folder)\s+(?:called\s+|named\s+)?([^\s]+)",
    r"make\s+(?:a\s+)?(?:new\s+)?(?:dir(?:ectory)?|folder)\s+(?:called\s+|named\s+)?([^\s]+)",
    r"mkdir\s+([^\s]+)",
    r"new\s+(?:dir(?:ectory)?|folder)\s+(?:called\s+|named\s+)?([^\s]+)",
]

# Raw PowerShell / CMD commands typed directly — pass straight through
_RAW_PASSTHROUGH_PREFIXES = (
    "get-", "set-", "new-", "remove-", "invoke-", "start-", "stop-",
    "write-", "read-", "select-", "where-", "format-", "sort-",
    "test-", "copy-", "move-", "rename-", "clear-", "add-",
    "$", "@", "if ", "for ", "foreach", "while ", "function ",
    "echo ", "ping ", "tracert", "ipconfig", "netstat",
    "tasklist", "taskkill", "sfc ", "chkdsk", "reg ",
)


def _safe_name(name: str) -> bool:
    return bool(name) and not any(c in name for c in '/&|;`$()"\'')


def _extract_name(user_input: str, patterns: list[str]) -> str | None:
    for pattern in patterns:
        match = re.search(pattern, user_input, re.IGNORECASE)
        if match:
            name = match.group(1).strip().strip("'\"")
            if _safe_name(name):
                return name
    return None


def detect_win_task(user_input: str) -> str | None:
    """
    Return a hardcoded PowerShell command if the input matches a known task.
    Order: raw passthrough → dynamic file/dir → static keywords.
    """
    stripped = user_input.strip()
    lower    = stripped.lower()

    # 1. Raw PowerShell / CMD passthrough — user typed an actual command
    if any(lower.startswith(p) for p in _RAW_PASSTHROUGH_PREFIXES):
        return stripped     # run exactly as typed, skip AI entirely

    # 2. Dynamic: create file
    if any(kw in lower for kw in ["create file", "make file", "new file", "touch "]):
        name = _extract_name(user_input, _CREATE_FILE_PATTERNS)
        if name:
            return f"New-Item -ItemType File -Name '{name}'"

    # 3. Dynamic: create directory / folder
    if any(kw in lower for kw in ["create dir", "make dir", "new dir", "create folder",
                                    "make folder", "new folder", "mkdir "]):
        name = _extract_name(user_input, _CREATE_DIR_PATTERNS)
        if name:
            return f"New-Item -ItemType Directory -Name '{name}'"

    # 4. Static keyword tasks
    for task in WIN_TASKS.values():
        for keyword in task["keywords"]:
            if keyword in lower:
                return task["command"]

    return None