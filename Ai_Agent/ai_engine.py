from openai import OpenAI
from config import GITHUB_TOKEN, AZURE_BASE_URL, AI_MODEL
from prompt_loader import load_system_prompt

client = OpenAI(api_key=GITHUB_TOKEN, base_url=AZURE_BASE_URL)

SYSTEM_PROMPT = load_system_prompt()


# def get_ai_command(user_input: str) -> str | None:
#     """
#     Call the AI model to convert natural language into a Linux command.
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
#         # Strip markdown fences if the model accidentally adds them
#         cmd = (
#             raw.replace("```bash", "")
#                .replace("```sh", "")
#                .replace("```", "")
#                .strip()
#         )
#         if cmd == "CANNOT_HELP":
#             print("[AI] Model indicated it cannot help with this request.")
#             return None
#         return cmd or None

#     except Exception as e:
#         print(f"[ERROR] AI API call failed: {e}")
#         return None


from safety import is_safe

def get_ai_command(user_input: str) -> str | None:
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
            raw.replace("```bash", "")
               .replace("```sh", "")
               .replace("```", "")
               .strip()
        )

        if not cmd:
            return None

        # ✅ ADD THIS SAFETY CHECK
        safe, _ = is_safe(cmd)
        if not safe:
            print("[BLOCKED] AI generated unsafe command")
            return None

        return cmd

    except Exception as e:
        print(f"[ERROR] AI API call failed: {e}")
        return None