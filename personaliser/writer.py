"""Write the personal first line."""
from __future__ import annotations

import re

from . import llm

SYSTEM = """You write the first line of a cold email. Rules:
- One sentence, 12-25 words, plain and specific to something real on their website (a product, a launch, a market, a claim).
- No flattery words: love, amazing, impressive, great, awesome, incredible.
- Do not pitch, do not mention AI, do not ask a question, no emojis, no exclamation marks.
- If the website gives nothing specific, reply exactly: SKIP"""

BANNED = re.compile(r"\b(love|amazing|impressive|incredible|awesome|great)\b|!|\?", re.I)


def valid(line: str) -> bool:
    words = len(line.split())
    return 8 <= words <= 30 and not BANNED.search(line) and line.upper() != "SKIP"


def first_line(first_name: str, company: str, research: dict | None) -> str | None:
    if not research or not research.get("text"):
        return None
    prompt = (f"Prospect: {first_name} at {company}.\nWebsite content:\n{research['text']}\n\n"
              "Write the first line.")
    for _ in range(2):
        line = llm.complete(prompt, SYSTEM).strip().strip('"')
        if valid(line):
            return line
    return None
