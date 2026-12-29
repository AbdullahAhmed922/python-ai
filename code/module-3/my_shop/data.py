"""Loads and saves business data from business.json."""

import json
from pathlib import Path

# Why: anchor path to this file so imports work regardless of current working directory.
DATA_PATH = Path(__file__).parent.parent / "business.json"


def load_data() -> dict:
    """Return parsed business.json, or a safe empty structure if missing."""
    if not DATA_PATH.exists():
        return {"name": "My Shop", "currency": "PKR", "items": {}}
    with DATA_PATH.open("r", encoding="utf-8") as f:
        return json.load(f)


def save(data: dict) -> None:
    """Write business data back to business.json with readable formatting."""
    with DATA_PATH.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    loaded = load_data()
    assert isinstance(loaded, dict), "business.json must load as a dict"
    assert "items" in loaded, "data must contain an 'items' key"
    print("data.py tests passed:", list(loaded.keys()))
