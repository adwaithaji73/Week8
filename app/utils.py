import json
import re
from typing import Any

try:
    import tiktoken
except Exception:  # pragma: no cover
    tiktoken = None


def safe_json_loads(raw_text: str) -> dict[str, Any]:
    text = raw_text.strip()

    if text.startswith("```"):
        text = re.sub(r"^```[a-zA-Z]*\s*", "", text)
        text = re.sub(r"\s*```$", "", text)

    match = re.search(r"\{.*\}", text, re.S)
    if match:
        text = match.group(0)

    return json.loads(text)


def count_tokens(text: str, encoding_name: str = "cl100k_base") -> int:
    if not text:
        return 0

    if tiktoken is not None:
        try:
            encoding = tiktoken.get_encoding(encoding_name)
            return len(encoding.encode(text))
        except Exception:
            pass

    return max(1, len(text.split()))