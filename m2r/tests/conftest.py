"""Add m2r/ to sys.path so 'import m2r' works from tests/.

The package lives at m2r/m2r/, so m2r/ must be on sys.path.
"""
from __future__ import annotations
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
