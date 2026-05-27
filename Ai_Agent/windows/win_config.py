# import os
# from dotenv import load_dotenv

# load_dotenv()

# # ── Windows / WinRM connection 
# WIN_HOST     = os.getenv("WIN_HOST")
# WIN_USER     = os.getenv("WIN_USER")
# WIN_PASS     = os.getenv("WIN_PASS")
# WIN_PORT     = os.getenv("WIN_PORT", "5985")
# WIN_USE_SSL  = os.getenv("WIN_USE_SSL", "false").lower() == "true"

# PROTOCOL = "https" if WIN_USE_SSL else "http"
# ENDPOINT = f"{PROTOCOL}://{WIN_HOST}:{WIN_PORT}/wsman"

# # ── AI model (shared with Linux side) 
# GITHUB_TOKEN   = os.getenv("GITHUB_TOKEN")
# AZURE_BASE_URL = "https://models.inference.ai.azure.com"
# AI_MODEL       = "gpt-4o-mini"

# # ── Prompt file 
# WIN_PROMPT_FILE = os.getenv("WIN_PROMPT_FILE", "windows/win_prompt.md")



import os
from dotenv import load_dotenv

load_dotenv()

# Current Windows user (read from environment — no .env entry needed)
WIN_USERNAME = os.environ.get("USERNAME", "user")
WIN_USER     = os.environ.get("USERDOMAIN", "") + "\\" + WIN_USERNAME

# AI settings (shared with Linux side)
GITHUB_TOKEN   = os.getenv("GITHUB_TOKEN")
AZURE_BASE_URL = "https://models.inference.ai.azure.com"
AI_MODEL       = "gpt-4o-mini"

# Windows-specific prompt file
WIN_PROMPT_FILE = "windows/win_prompt.md"

# Default working directory — resolved from environment, not hardcoded
WIN_DEFAULT_DIR = os.environ.get("USERPROFILE", f"C:\\Users\\{WIN_USERNAME}")