"""Certainty Factor: CF aturan = min(CF premis) x CF pakar,
digabung dengan CFa + CFb x (1 - CFa)."""
import json
from pathlib import Path

TKB_PATH = Path(__file__).resolve().parent.parent / "knowledge_base" / "aturan_ancaman.json"


def load_threats(path=TKB_PATH):
    with open(path, encoding="utf-8") as file:
        return json.load(file)


def certainty(user_cf, tkb):
    """user_cf: {kode_fakta: 0..1}. Hasil terurut dari CF tertinggi."""
    results = {}
    for rule in tkb["rules"]:
        premise = min(user_cf.get(code, 0) for code in rule["if"])
        if premise <= 0:
            continue
        value = premise * rule["cf"]
        item = results.setdefault(rule["then"], {"cf": 0.0, "steps": []})
        old = item["cf"]
        item["cf"] = old + value * (1 - old)
        item["steps"].append(
            f"{rule['id']} ({' DAN '.join(rule['if'])}): {premise:.2f} x {rule['cf']:.2f} "
            f"= {value:.3f}; gabungan {old:.3f} -> {item['cf']:.3f}")
    return sorted(results.items(), key=lambda pair: -pair[1]["cf"])
