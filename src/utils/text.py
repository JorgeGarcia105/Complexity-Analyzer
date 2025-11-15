"""Utility helpers for text preprocessing."""

from __future__ import annotations

import re


def normalize_whitespace(text: str) -> str:
    """Collapse multiple whitespace characters into simple spaces."""
    return re.sub(r"\s+", " ", text).strip()
