"""Jalankan: python -m tests.uji_pengembangan"""
from app.aplikasi_web import KB, TKB, result
from engine.backward_chaining import backward_chain
from engine.certainty_factor import certainty

cf = dict(certainty({"F01": 1.0, "F10": 1.0}, TKB))["K1"]["cf"]
checks = [
    ("CF gabungan F01+F10 = 0.92", abs(cf - 0.92) < 1e-9),
    ("CF memakai keyakinan pengguna", abs(certainty({"F07": 0.4}, TKB)[0][1]["cf"] - 0.32) < 1e-9),
    ("Backward: F01+F05 membuktikan risiko tinggi", backward_chain("risiko_tinggi", {"F01", "F05"}, KB["rules"])[0]),
    ("Backward: F01 saja tidak cukup", not backward_chain("risiko_tinggi", {"F01"}, KB["rules"])[0]),
    ("Form kosong ditolak", "wajib dijawab" in result({})),
]
for name, ok in checks:
    print("SESUAI" if ok else "TIDAK ", name)
print(f"{sum(ok for _, ok in checks)}/{len(checks)} sesuai")
