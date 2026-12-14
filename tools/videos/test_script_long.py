#!/usr/bin/env python3
"""Unit test: spoken_row() refuses a table row whose cell count differs from the headers.
    python3 tools/videos/test_script_long.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from script_long import spoken_row  # noqa: E402

heads = ["Subject", "Verb", "Example"]
assert spoken_row(heads, ["I", "am", "I'm Anna."]) == "Subject: I. Verb: am. Example: I'm Anna."
for bad in (["I", "am"], ["I", "am", "I'm Anna.", "extra"]):
    try:
        spoken_row(heads, bad, "test, section 1, row 1")
    except SystemExit as e:
        assert "test, section 1, row 1" in str(e) and f"{len(bad)} cells" in str(e)
    else:
        raise AssertionError(f"row {bad} was accepted")
print("OK: spoken_row checks cell counts")
