import json
from pathlib import Path
from pathogen_tide_monitor import Invention

def test_all_verified_cases():
    cases = json.loads(Path(__file__).with_name("pathogen_tide_monitor.cases.json").read_text())["cases"]
    inv = Invention()
    for c in cases:
        for s in c.get("setup", []):
            getattr(inv, s["call"])(*s.get("args", []))
        got = getattr(inv, c["call"])(*c.get("args", []))
        exp = c["expect"]
        if exp["type"] == "equals":
            assert got == exp["value"]
        elif exp["type"] == "approx":
            assert abs(float(got) - float(exp["value"])) <= exp.get("tol", 1e-3)
        elif exp["type"] == "in_range":
            assert exp["min"] <= float(got) <= exp["max"]
        elif exp["type"] == "contains":
            assert exp["value"] in got
