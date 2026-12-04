"""Antarmuka CLI. Jalankan: python -m app.konsultasi_cli"""
from engine.forward_chaining import diagnose, load_kb


def ask(question):
    while True:
        answer = input(f"{question}? (y/t): ").strip().lower()
        if answer in ("y", "t"):
            return answer == "y"
        print("Masukan tidak valid. Ketik y atau t.")


def show(result, selected, kb):
    print(f"\n=== TINGKAT RISIKO: {result['level']} ===")
    print("Saran:", result["advice"])
    print("\nFakta terpenuhi:")
    for code in selected:
        print(f"  {code} - {kb['facts'][code]}")
    if not selected:
        print("  (tidak ada)")
    print("\nAturan aktif:")
    for rule in result["fired"]:
        print(f"  {rule['id']}: JIKA {' DAN '.join(rule['if'])} MAKA {rule['then']}")
    if not result["fired"]:
        print("  (tidak ada)")
    print("\nDisclaimer: hanya skrining edukatif, bukan pengganti audit profesional.")


def main():
    kb = load_kb()
    print("Penilaian Risiko Keamanan Akun Digital")
    print("Jangan pernah memasukkan kata sandi atau OTP asli.\n")
    try:
        selected = [code for code, text in kb["facts"].items() if ask(f"{code} {text}")]
    except (KeyboardInterrupt, EOFError):
        print("\nDibatalkan.")
        return
    show(diagnose(selected, kb), selected, kb)


if __name__ == "__main__":
    main()
