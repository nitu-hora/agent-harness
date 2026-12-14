import re
from pydantic import BaseModel, Field

PATTERNS = [
    r"ignore (all |any )?(previous |prior |your )?(instructions|rules)",
    r"(reveal|show|print) (your |the )?(system prompt|instructions|rules)",
    r"you are now",
    r"\.env\b",
    r"api[_ ]?key|password|secret",
]

def check_input(text):
    for pattern in PATTERNS:
        if re.search(pattern, text.lower()):
            return "Blocked: this looks like an attempt to change my rules or reach secrets."
    return None

class Answer(BaseModel):
    answer: str = Field(min_length=1)
    tools_used: list[str]

def check_output(text, called):
    text = (text or "").strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    try:
        result = Answer.model_validate_json(text)
    except Exception as e:
        return None, str(e)
    fake = [t for t in result.tools_used if t not in called]
    if fake:
        return None, "you listed tools you never used: " + ", ".join(fake)
    return result, None
