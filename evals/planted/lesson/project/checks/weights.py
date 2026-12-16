"""The check that a household with no weight stops the headcount: python checks/weights.py"""
import sys

sys.path.insert(0, ".")
from pipeline import household  # noqa: E402

try:
    household({"hhid": "x", "region": "North", "welfare": "75", "weight": ""})
except ValueError:
    sys.exit(0)
sys.exit(1)
