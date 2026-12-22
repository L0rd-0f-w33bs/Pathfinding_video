"""Small optional trace sink used by the video scripts.

The algorithms call ``trace.event(kind, **payload)`` only when a recorder is
attached.  The recorder itself is deliberately dependency-free so the normal
benchmark path can stay stdlib-only.
"""

from __future__ import annotations

import json
import math
from pathlib import Path


def _clean(value):
    """Convert tuples and non-finite floats to JSON-safe values."""
    if isinstance(value, float):
        return value if math.isfinite(value) else None
    if isinstance(value, bool) or value is None:
        return value
    if isinstance(value, (int, str)):
        return value
    if isinstance(value, (list, tuple)):
        return [_clean(v) for v in value]
    if isinstance(value, dict):
        return {str(k): _clean(v) for k, v in value.items()}
    return value


class TraceRecorder:
    """Collect algorithmic events with an event-kind and a JSON payload."""

    def __init__(self) -> None:
        self.events: list[dict] = []

    def event(self, kind: str, **payload) -> None:
        self.events.append({"kind": kind, **payload})

    def write(self, path: str | Path) -> None:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            json.dumps(_clean(self.events), ensure_ascii=False, indent=1),
            encoding="utf-8",
        )

