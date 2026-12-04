# Sistem Pakar Penilaian Risiko Keamanan Akun Digital

Aplikasi CLI yang menilai risiko akun (RENDAH/SEDANG/TINGGI) dari kebiasaan pengguna.

**Identitas:** Nama: MOZA HILAL SUHERMAN | NIM: 241011402860

> **Disclaimer:** hanya untuk edukasi/skrining awal, bukan pengganti audit keamanan profesional. Jangan memasukkan kata sandi atau OTP asli.

## Teknologi dan Cara Menjalankan
Python 3.8+, tanpa pustaka tambahan. Tidak perlu instalasi lain. Jalankan dari folder proyek (di Windows dapat memakai `py`):

```bash
python -m app.konsultasi_cli          # aplikasi
python -m tests.uji_risiko   # pengujian
```

## Struktur
- `knowledge_base/aturan_risiko.json`: fakta, aturan, level
- `engine/forward_chaining.py`: inferensi
- `app/main.py`: antarmuka
- `tests/`: kasus uji

## Basis Pengetahuan
### Sumber Rujukan
- NIST SP 800-63B, Digital Identity Guidelines: https://pages.nist.gov/800-63-4/sp800-63b.html
- OWASP Authentication Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html
- CISA Secure Our World: https://www.cisa.gov/secure-our-world

Rujukan menjadi dasar praktik keamanan. Penggabungan aturan dan penetapan level risiko adalah **rancangan penyusun**, bukan standar resmi, dan belum divalidasi pakar.

### Fakta
| Kode | Fakta |
|---|---|
| F01 | Kata sandi yang sama dipakai di beberapa akun |
| F02 | Kata sandi lebih pendek dari 15 karakter |
| F03 | Kata sandi memuat nama, tanggal lahir, atau kata umum |
| F04 | Kata sandi pernah dibagikan kepada orang lain |
| F05 | Verifikasi dua langkah (2FA/MFA) tidak aktif |
| F06 | Email/nomor pemulihan tidak diatur atau sudah tidak aktif |
| F07 | Pernah memasukkan data login di tautan mencurigakan |
| F08 | Pernah memberikan kode OTP kepada orang lain |
| F09 | Ada notifikasi login dari perangkat/lokasi tak dikenal |
| F10 | Kata sandi tercantum dalam pemberitahuan kebocoran data |
| F11 | Pernah login di perangkat umum tanpa logout |
| F12 | Sistem operasi atau aplikasi jarang diperbarui |
| F13 | Memasang aplikasi dari sumber tidak resmi |
| F14 | Perangkat tidak memakai kunci layar |

### Aturan
| ID | JIKA | MAKA |
|---|---|---|
| R01 | F01 | kredensial_rentan |
| R02 | F02 DAN F03 | sandi_mudah_ditebak |
| R03 | sandi_mudah_ditebak | kredensial_rentan |
| R04 | F04 | kredensial_terekspos |
| R05 | F07 | kredensial_terekspos |
| R06 | F10 | kredensial_terekspos |
| R07 | F05 | login_lemah |
| R08 | F11 | sesi_terbuka |
| R09 | F12 DAN F13 | perangkat_rentan |
| R10 | F14 | akses_fisik_rentan |
| R11 | F02 | perlu_perbaikan |
| R12 | F06 | pemulihan_lemah |
| R13 | kredensial_rentan DAN login_lemah | risiko_tinggi |
| R14 | kredensial_terekspos DAN login_lemah | risiko_tinggi |
| R15 | F08 | risiko_tinggi |
| R16 | F09 | risiko_tinggi |
| R17 | sesi_terbuka | risiko_sedang |
| R18 | perangkat_rentan | risiko_sedang |
| R19 | kredensial_rentan | risiko_sedang |
| R20 | kredensial_terekspos | risiko_sedang |
| R21 | login_lemah | risiko_sedang |
| R22 | akses_fisik_rentan | risiko_sedang |
| R23 | pemulihan_lemah | risiko_sedang |
| R24 | F13 | perlu_perbaikan |
| R25 | F12 | perlu_perbaikan |
| R26 | F03 | perlu_perbaikan |
| R27 | perlu_perbaikan | risiko_sedang |

Metode ini tidak memakai bobot atau nilai kepastian.

## Metode Inferensi: Forward Chaining
1. Kumpulkan fakta dari jawaban "y".
2. Periksa aturan; aktifkan yang semua premisnya terpenuhi.
3. Tambahkan kesimpulannya sebagai fakta baru.
4. Ulangi sampai tidak ada aturan baru.
5. Ambil level tertinggi: TINGGI, lalu SEDANG; jika tidak ada, RENDAH.

### Contoh Penelusuran: input F02, F03, F05
| Langkah | Aturan | Fakta baru |
|---|---|---|
| 1 | R02 | sandi_mudah_ditebak |
| 2 | R03 | kredensial_rentan |
| 3 | R07 | login_lemah |
| 4 | R11 | perlu_perbaikan |
| 5 | R13 | risiko_tinggi |
| 6 | R19 | risiko_sedang |
| 7 | R21 | risiko_sedang |
| 8 | R26 | perlu_perbaikan |
| 9 | R27 | risiko_sedang |

Hasil akhir: **TINGGI**.

## Fitur Penjelasan
Aplikasi menampilkan level, saran, fakta terpenuhi, dan aturan aktif sesuai urutan penalaran.

## Skenario Pengujian
| ID | Input | Diharapkan | Keluaran | Status |
|---|---|---|---|---|
| TC01 | (kosong) | RENDAH | RENDAH | Sesuai |
| TC02 | F01 | SEDANG | SEDANG | Sesuai |
| TC03 | F01, F05 | TINGGI | TINGGI | Sesuai |
| TC04 | F02 | SEDANG | SEDANG | Sesuai |
| TC05 | F02, F03, F05 | TINGGI | TINGGI | Sesuai |
| TC06 | F07, F05 | TINGGI | TINGGI | Sesuai |
| TC07 | F08 | TINGGI | TINGGI | Sesuai |
| TC08 | F09 | TINGGI | TINGGI | Sesuai |
| TC09 | F11 | SEDANG | SEDANG | Sesuai |
| TC10 | F12, F13 | SEDANG | SEDANG | Sesuai |

## Pengembangan UAS
Versi lama: CLI, Forward Chaining, 3 level risiko. Tambahan versi ini:
- Antarmuka web dengan validasi dan tombol ulang: `python -m app.aplikasi_web`, buka http://localhost:8000
- Certainty Factor untuk 6 jenis ancaman (`knowledge_base/aturan_ancaman.json`, aturan C01-C15)
- Backward Chaining untuk membuktikan tujuan
- Pengujian tambahan: `python -m tests.uji_pengembangan`

Nilai CF adalah asumsi penyusun dan belum divalidasi pakar. Jawaban dengan keyakinan di atas 0 dianggap fakta pada Forward dan Backward Chaining.

**Pengungkapan AI:** pengembangan versi UAS dibantu AI generatif (Claude).
