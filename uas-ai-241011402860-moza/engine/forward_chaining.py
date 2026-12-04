"""Mesin inferensi Forward Chaining."""
import json
from pathlib import Path

KB_PATH = Path(__file__).resolve().parent.parent / "knowledge_base" / "aturan_risiko.json"


def load_kb(path=KB_PATH):
    with open(path, encoding="utf-8") as file:
        return json.load(file)


def forward_chain(initial_facts, rules):
    """Aktifkan aturan berulang sampai tidak ada aturan baru yang terpenuhi."""
    facts, fired = set(initial_facts), []
    changed = True
    while changed:
        changed = False
        for rule in rules:
            # Setiap aturan hanya aktif sekali; semua premis harus terpenuhi (AND).
            if rule not in fired and set(rule["if"]) <= facts:
                fired.append(rule)
                facts.add(rule["then"])
                changed = True
    return facts, fired


def diagnose(initial_facts, kb):
    unknown = set(initial_facts) - set(kb["facts"])
    if unknown:
        raise ValueError(f"Kode fakta tidak dikenal: {sorted(unknown)}")
    facts, fired = forward_chain(initial_facts, kb["rules"])
    # Daftar level terurut dari prioritas tertinggi.
    level, advice = next(
        ((name, text) for goal, name, text in kb["levels"] if goal in facts),
        kb["default"],
    )
    return {"level": level, "advice": advice, "fired": fired}
