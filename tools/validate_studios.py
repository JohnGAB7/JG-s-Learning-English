#!/usr/bin/env python3
"""Validate every Studio activity (one per Studio and level, plus Memory) against the canonical lesson corpus."""

import build
from studios import ACTIVITIES, validate_activities


def main():
    all_errors = []
    for language in ("en", "fr"):
        build.load(language)
        errors = validate_activities(ACTIVITIES, build.NOTIONS)
        all_errors.extend(f"{language}: {error}" for error in errors)

    if all_errors:
        print("\n".join(all_errors))
        raise SystemExit(1)

    print(f"OK: {len(ACTIVITIES)} Studio activities (one per Studio and level) · stable IDs · bilingual outcomes/durations · completion rules · source lessons · CEFR levels · quiz evidence · FR/EN lesson corpora")


if __name__ == "__main__":
    main()
