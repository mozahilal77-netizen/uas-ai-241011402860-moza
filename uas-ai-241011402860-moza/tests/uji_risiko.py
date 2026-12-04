"""Jalankan: python -m tests.uji_risiko"""
import json
from pathlib import Path
from engine.forward_chaining import diagnose, load_kb

kb = load_kb()
cases = json.loads(Path(__file__).with_name("kasus_uji.json").read_text())
passed = 0
for case in cases:
    actual = diagnose(case["input"], kb)["level"]
    ok = actual == case["expected"]
    passed += ok
    print(case["id"], case["input"], case["expected"], actual, "SESUAI" if ok else "TIDAK")
print(f"{passed}/{len(cases)} sesuai")
