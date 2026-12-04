"""Backward Chaining: mulai dari tujuan, cari fakta pendukungnya."""


def backward_chain(goal, facts, rules, depth=0, seen=frozenset()):
    """Kembalikan (terbukti, jejak_penalaran)."""
    pad = "  " * depth
    if goal in facts:
        return True, [f"{pad}{goal}: ada pada jawaban"]
    candidates = [r for r in rules if r["then"] == goal]
    if not candidates or goal in seen:
        return False, [f"{pad}{goal}: tidak terpenuhi"]
    trace = []
    for rule in candidates:
        trace.append(f"{pad}Coba {rule['id']} untuk {goal}")
        for premise in rule["if"]:
            ok, sub = backward_chain(premise, facts, rules, depth + 1, seen | {goal})
            trace += sub
            if not ok:
                break
        else:
            trace.append(f"{pad}{goal}: TERBUKTI lewat {rule['id']}")
            return True, trace
    return False, trace + [f"{pad}{goal}: tidak terbukti"]
