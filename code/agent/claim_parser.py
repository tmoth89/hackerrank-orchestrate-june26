# code/agent/claim_parser.py

from agent.backends.mlx_backend import MLXBackend
from utils.transcript import log_turn


def extract_claim(text):


    backend = MLXBackend()


    prompt = f"""

You are a claims intake agent.

Extract the damage claim.

Return ONLY JSON:

{{
"issue_type":"",
"object_part":"",
"damage_description":""
}}


Conversation:

{text}

"""


    log_turn("user", prompt)
    try:
        result = backend.analyze_text(prompt)
    except Exception as e:
        log_turn("system", f"ERROR: {repr(e)}")
        raise
    log_turn("assistant", str(result))
    return result