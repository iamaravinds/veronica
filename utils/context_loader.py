"""
Load context/rule files from the context/ directory (Cursor-style .mdc/.md with frontmatter).
"""

import os
import re
from pathlib import Path
from typing import Optional

# Default context dir: project root / context
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CONTEXT_DIR = PROJECT_ROOT / "context"


def _parse_frontmatter(text: str) -> tuple[dict, str]:
    """Split YAML frontmatter and body. Returns (frontmatter_dict, body)."""
    text = text.strip()
    if not text.startswith("---"):
        return {}, text
    parts = text.split("---", 2)
    if len(parts) < 3:
        return {}, text
    fm_lines = parts[1].strip().splitlines()
    body = parts[2].strip()
    fm = {}
    for line in fm_lines:
        if ":" in line:
            key, _, value = line.partition(":")
            key = key.strip().lower()
            value = value.strip()
            if key == "alwaysapply":
                fm["alwaysApply"] = value.lower() in ("true", "1", "yes")
            elif key == "tags":
                # Support "a, b" or "[a, b]"
                value = re.sub(r"^\[|\]$", "", value)
                fm["tags"] = [t.strip() for t in value.split(",") if t.strip()]
            elif key == "globs":
                fm["globs"] = value
            elif key == "description":
                fm["description"] = value
    return fm, body


def _collect_files(context_dir: Path) -> list[tuple[Path, str]]:
    """Yield (file_path, content) for all .md and .mdc under context_dir."""
    if not context_dir.is_dir():
        return []
    out = []
    for path in sorted(context_dir.rglob("*")):
        if path.suffix.lower() in (".md", ".mdc") and path.name.upper() != "README.MD":
            try:
                out.append((path, path.read_text(encoding="utf-8")))
            except Exception:
                pass
    return out


def load_context_rules(
    context_dir: Optional[os.PathLike] = None,
    include_tags: Optional[list[str]] = None,
    include_always: bool = True,
) -> str:
    """
    Load all applicable context/rule files and return a single string to inject into the system prompt.

    - include_always: if True, include files with alwaysApply: true
    - include_tags: if set, include files that have any of these tags. If None, only always-apply rules are included.
    """
    base = Path(context_dir) if context_dir else DEFAULT_CONTEXT_DIR
    files = _collect_files(base)
    if not files:
        return ""

    chosen: list[tuple[str, str]] = []  # (label, body)

    for path, content in files:
        fm, body = _parse_frontmatter(content)
        if not body:
            continue
        # No frontmatter => treat as always-apply context
        always = fm.get("alwaysApply", False) if fm else True
        tags = fm.get("tags") or []
        label = fm.get("description") or path.stem

        if include_always and always:
            chosen.append((label, body))
        elif include_tags and tags and any(t in include_tags for t in tags):
            chosen.append((label, body))

    if not chosen:
        return ""

    parts = []
    for label, body in chosen:
        parts.append(f"[Context: {label}]\n{body}")
    return "\n\n".join(parts)


def get_context_dir() -> Path:
    """Return the resolved context directory (from env or default)."""
    from config import Config
    if getattr(Config, "CONTEXT_DIR", None):
        p = Path(Config.CONTEXT_DIR)
        if not p.is_absolute():
            p = PROJECT_ROOT / p
        return p
    return DEFAULT_CONTEXT_DIR
