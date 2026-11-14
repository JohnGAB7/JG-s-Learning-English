#!/usr/bin/env python3
"""Validate stable IDs and publication completeness in the Speak catalogue."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent / "data"))

from speaking import CATALOGUE, validate_catalogue


def main():
    validate_catalogue()
    assert len(CATALOGUE["categories"]) == 6
    assert len(CATALOGUE["topics"]) == 43
    assert CATALOGUE["entry_point"]["id"] == "start-from-zero"
    assert CATALOGUE["entry_point"]["level"] == "pre-A1"

    published = [
        (topic["id"], level)
        for topic in CATALOGUE["topics"]
        for level, unit in topic["levels"].items()
        if unit["status"] == "published"
    ]
    assert set(published) == {
        ("my-morning-routine", "A1"),
        ("food-cooking-restaurants", "A2"),
    }, published
    print(
        f"OK: {len(CATALOGUE['categories'])} universes, "
        f"{len(CATALOGUE['topics'])} topics, "
        f"{len(published)} complete published pilot units"
    )


if __name__ == "__main__":
    main()
