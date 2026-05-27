from pathlib import Path
from windows.win_config import WIN_PROMPT_FILE


def load_win_prompt(path: str = WIN_PROMPT_FILE) -> str:
    """Load Windows PowerShell system prompt — required, no fallback."""
    prompt_path = Path(path)

    if not prompt_path.exists():
        raise FileNotFoundError(
            f"[FATAL] Windows prompt file '{path}' not found.\n"
            f"Create '{path}' next to main.py and try again."
        )

    content = prompt_path.read_text(encoding="utf-8").strip()

    if not content:
        raise ValueError(
            f"[FATAL] Windows prompt file '{path}' is empty.\n"
            f"Add your PowerShell system prompt to '{path}' and try again."
        )

    print(f"[INFO] Loaded Windows prompt from '{path}' ({len(content)} chars)")
    return content