#!/usr/bin/env python3
"""Public transport accessibility of a city from its GTFS timetable.

Usage:
    python3 scripts/accessibility.py fetch-inputs data/sofia
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # noqa: WPS221  # fixed bootstrap line shared by every script
from accessmetrics.cli import main

if __name__ == '__main__':
    main()
