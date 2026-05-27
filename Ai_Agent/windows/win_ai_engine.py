# from openai import OpenAI
# from windows.win_config import GITHUB_TOKEN, AZURE_BASE_URL, AI_MODEL
# from windows.win_prompt_loader import load_win_prompt

# client = OpenAI(api_key=GITHUB_TOKEN, base_url=AZURE_BASE_URL)

# SYSTEM_PROMPT = load_win_prompt()


# def get_win_ai_command(user_input: str) -> str | None:
#     """
#     Call the AI model to convert natural language into a PowerShell command.
#     Returns the command string, or None on failure.
#     """
#     try:
#         response = client.chat.completions.create(
#             model=AI_MODEL,
#             max_tokens=256,
#             messages=[
#                 {"role": "system", "content": SYSTEM_PROMPT},
#                 {"role": "user",   "content": user_input},
#             ],
#         )
#         raw = response.choices[0].message.content.strip()

#         # Strip any markdown fences the model might add
#         cmd = (
#             raw.replace("```powershell", "")
#                .replace("```ps1", "")
#                .replace("```", "")
#                .strip()
#         )

#         if cmd.upper() == "CANNOT_HELP":
#             print("[AI] Model indicated it cannot help with this request.")
#             return None

#         return cmd or None

#     except Exception as e:
#         print(f"[ERROR] AI API call failed: {e}")
#         return None


from openai import OpenAI
from windows.win_config import GITHUB_TOKEN, AZURE_BASE_URL, AI_MODEL
from windows.win_prompt_loader import load_win_prompt

client = OpenAI(
    api_key=GITHUB_TOKEN,
    base_url=AZURE_BASE_URL,
    timeout=15.0,       # 15s total — fail fast instead of hanging forever
    max_retries=1,      # one retry on transient errors, then give up
)

SYSTEM_PROMPT = load_win_prompt()


def get_win_ai_command(user_input: str) -> str | None:
    """
    Call the AI model to convert natural language into a PowerShell command.
    Returns the command string, or None on failure.
    """
    try:
        response = client.chat.completions.create(
            model=AI_MODEL,
            max_tokens=256,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user",   "content": user_input},
            ],
        )
        raw = response.choices[0].message.content.strip()

        cmd = (
            raw.replace("```powershell", "")
               .replace("```ps1", "")
               .replace("```", "")
               .strip()
        )

        if cmd.upper() == "CANNOT_HELP":
            print("[AI] Model indicated it cannot help with this request.")
            return None

        return cmd or None

    except Exception as e:
        print(f"[ERROR] AI call failed: {e}")
        return None