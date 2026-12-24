"""Reading the files of this folder."""

import json
from pathlib import Path


class Refused(Exception):
    """A file that must not be published, with the reason for people."""


def is_count(value: object) -> bool:
    return type(value) is int and value >= 1


def read_json(path: Path) -> dict:
    try:
        return parse_json(path.read_bytes())
    except (OSError, ValueError) as why:
        raise Refused(f"{path.name}: {why}") from None


def parse_json(text: bytes) -> dict:
    content = json.loads(text, object_pairs_hook=without_repeated_keys)
    if not isinstance(content, dict):
        raise ValueError("not a JSON object")
    return content


def without_repeated_keys(pairs: list) -> dict:
    """JSON lets a key repeat and the last one wins, which could hide a change in review."""
    content = dict(pairs)
    if len(content) != len(pairs):
        raise ValueError("a key is there twice")
    return content
