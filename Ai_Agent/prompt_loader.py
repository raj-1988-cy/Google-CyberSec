from pathlib import Path
from config import PROMPT_FILE


def load_system_prompt(path: str = PROMPT_FILE) -> str:
    """Load system prompt from prompt.md — required, no fallback."""
    prompt_path = Path(path)

    if not prompt_path.exists():
        raise FileNotFoundError(
            f"[FATAL] Prompt file '{path}' not found.\n"
            f"Create '{path}' next to main.py and try again."
        )

    content = prompt_path.read_text(encoding="utf-8").strip()

    if not content:
        raise ValueError(
            f"[FATAL] Prompt file '{path}' is empty.\n"
            f"Add your system prompt to '{path}' and try again."
        )

    print(f"[INFO] Loaded system prompt from '{path}' ({len(content)} chars)")
    return content