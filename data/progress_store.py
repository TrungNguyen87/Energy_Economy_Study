"""A tiny local-file progress store, so quiz/practice/game results survive a restart.

This app has no login and no server-side database, by design (see the README: "no
external data or API calls"). So this isn't a multi-user account system: it's a single
save-game slot for whoever is running the app on this machine, the same way a
single-player game remembers your high score. Everyone who runs `streamlit run app.py`
from this checkout shares one file.

Stored at ``.streamlit/progress.json`` (that directory is already gitignored), so it's
never committed and never touches a network. Delete the file, or use the "Reset my
progress" button on the landing page, to start clean.
"""

import json
from pathlib import Path

PROGRESS_PATH = Path(__file__).resolve().parent.parent / ".streamlit" / "progress.json"


def load() -> dict:
    """Return the whole progress dict, or {} if nothing's been saved yet (or it's corrupt)."""
    try:
        return json.loads(PROGRESS_PATH.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return {}


def save_all(data: dict) -> None:
    PROGRESS_PATH.parent.mkdir(parents=True, exist_ok=True)
    PROGRESS_PATH.write_text(json.dumps(data, indent=2), encoding="utf-8")


def get(key: str, default=None):
    return load().get(key, default)


def set_key(key: str, value) -> None:
    """Read-modify-write a single top-level key. Simple, not safe against concurrent
    writers, fine for a single local user clicking through one browser tab."""
    data = load()
    data[key] = value
    save_all(data)


def reset() -> None:
    save_all({})
