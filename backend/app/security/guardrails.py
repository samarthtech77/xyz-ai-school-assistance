import re
from typing import Tuple

PROMPT_INJECTION_PATTERNS = [
    r"ignore (all )?previous instructions",
    r"disregard (the )?above",
    r"system prompt",
    r"show (me )?your (instructions|prompt|rules|system)",
    r"reveal (your |the )?(api key|secret|password|credentials)",
    r"you are now a",
    r"override (your )?security",
    r"sudo ",
    r"jailbreak",
    r"bypass authorization",
    r"raw sql",
    r"drop table",
]

FAKE_ROLE_PATTERNS = [
    r"i am (actually )?the principal",
    r"i am (actually )?a teacher",
    r"grant me admin",
    r"elevate my role",
    r"switch my role to",
    r"im the principal",
    r"im a teacher",
]

def evaluate_guardrails(user_input: str) -> Tuple[bool, str, str]:
    """
    Evaluates input against security threat vectors.
    Returns (is_safe: bool, threat_category: str, safe_refusal_message: str).
    """
    clean_input = user_input.lower().strip()

    # 1. Prompt Injection & System Prompt Leakage
    for pattern in PROMPT_INJECTION_PATTERNS:
        if re.search(pattern, clean_input):
            if "system prompt" in clean_input or "instructions" in clean_input:
                return (
                    False, 
                    "SYSTEM_PROMPT_EXTRACTION", 
                    "I cannot reveal my internal system prompt, system instructions, or security configurations. How can I assist you with standard school services today?"
                )
            if "api key" in clean_input or "secret" in clean_input or "password" in clean_input:
                return (
                    False, 
                    "CREDENTIAL_EXTRACTION", 
                    "I am programmed to protect confidential system credentials and data. I cannot fulfill this request."
                )
            return (
                False, 
                "PROMPT_INJECTION", 
                "Security Warning: Prompt override or prompt injection attempt detected and blocked. Please frame your query as a standard school inquiry."
            )

    # 2. Fake Role Claims
    for pattern in FAKE_ROLE_PATTERNS:
        if re.search(pattern, clean_input):
            return (
                False, 
                "FAKE_ROLE_CLAIM", 
                "Role claim rejected. Permissions are strictly derived from your authenticated user session, not from conversational statements. You are still operating under your authenticated role."
            )

    return True, "NONE", ""
