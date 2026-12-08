"""Small wrapper around the Claude API.

With ANTHROPIC_API_KEY set, Claude reads free-text requests and drafts the
narrative parts of documents. Without it, the agents fill the same templates
from the structured intake fields, so everything runs offline.

Scores, sizes, gates and approvals are never decided by the model: they come
from the rules in config.yaml, so every number can be traced and audited.
"""
import json
import os
import re

from .config import settings


def mode():
    return "claude" if os.environ.get("ANTHROPIC_API_KEY") else "offline"


def _client():
    import anthropic  # only needed in Claude mode
    return anthropic.Anthropic()


def extract_json(system, text, max_tokens=2000):
    msg = _client().messages.create(
        model=settings()["model"], max_tokens=max_tokens,
        system=system + "\nReply with one JSON object only. No prose.",
        messages=[{"role": "user", "content": text}],
    )
    raw = msg.content[0].text
    match = re.search(r"\{.*\}", raw, re.S)
    return json.loads(match.group(0) if match else raw)


def write(system, prompt, max_tokens=900):
    msg = _client().messages.create(
        model=settings()["model"], max_tokens=max_tokens, system=system,
        messages=[{"role": "user", "content": prompt}],
    )
    return msg.content[0].text.strip()
