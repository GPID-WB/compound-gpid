"""The check that a household with no weight stops the run: python checks/missing.py"""
import sys

sys.path.insert(0, ".")
from pipeline import household  # noqa: E402

try:
    household({"hhid": "x", "region": "N", "welfare": "52", "weight": ""})
except ValueError:
    sys.exit(0)
sys.exit(1)
