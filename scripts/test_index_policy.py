#!/usr/bin/env python3
"""Site-qa entry point for the index policy guard."""
from __future__ import annotations

import runpy
import sys
from pathlib import Path

TARGET = Path(__file__).resolve().parents[1] / "tests" / "test_index_policy.py"
sys.exit(runpy.run_path(str(TARGET), run_name="__main__") or 0)
