## Modul Dosen & Penilaian

Modul ini menangani alur kerja dosen dan perhitungan nilai akademik di **Mini SIAKAD UTB** dengan menjaga kompatibilitas terhadap skema Supabase (`krs_nilai`, `kelas_kuliah`) dan modul KRS/transkrip mahasiswa (`models/krs.py`).

### Komponen Utama
- `models/dosen.py`: Profil dosen, jadwal mengajar, daftar mahasiswa per kelas, input/ubah nilai (`simpan_nilai_mahasiswa`), rekap nilai perkuliahan, dan ubah password.
- `models/nilai.py`: Perhitungan Nilai Akhir (NA) serta konversi huruf dan bobot.
- `models/krs.py`: Konsumsi data `krs_nilai` untuk tampilan nilai, transkrip, dan IPK mahasiswa.

### Rumus & Skala Penilaian
- **Nilai Akhir (NA)**: `0.1 * Kehadiran + 0.2 * Tugas + 0.3 * UTS + 0.4 * UAS`
- **Konversi Huruf & Bobot** (selaras dengan `KRS.konversi_nilai`):
  - `>= 85`: `A` (4)
  - `>= 70`: `B` (3)
  - `>= 55`: `C` (2)
  - `>= 40`: `D` (1)
  - `< 40`: `E` (0)

### Konfigurasi `.env`
Pastikan file `.env` (terblokir `.gitignore`) berisi:
```env
SUPABASE_URL=<url_project_supabase>
SUPABASE_KEY=<anon_atau_service_key>

---

## 2. Draf `docs/modul-dosen-penilaian.md`

```markdown
# Dokumentasi Modul Dosen & Penilaian

## Alur `simpan_nilai_mahasiswa`
1. Membaca input ID KRS/Nilai serta komponen `kehadiran`, `tugas`, `uts`, dan `uas` (0–100).
2. Menghitung `NA` dan konversi huruf/bobot lewat `models/nilai.py`.
3. Menjalankan `UPDATE` ke `krs_nilai` (urutan pemanggilan Supabase client: `.update(payload)` lalu `.eq(...)` untuk menghindari error `SyncRequestBuilder` tanpa `.eq`).
4. Jika update via kandidat PK tidak mengembalikan baris, meminta *fallback* `nim` dan `id_kelas`.
5. Melakukan *retry* ringan apabila PostgREST mengembalikan `PGRST204` untuk kolom opsional (`nilai_huruf` / `nilai_akhir`).

## Checklist Pengujian Sebelum PR ke `develop`
- [ ] Login `dosen1` berhasil dan menu `1`–`7` tampil.
- [ ] Jadwal mengajar (`kelas_kuliah`) dan daftar mahasiswa (`krs_nilai` via `id_kelas`) terbaca tanpa `42703`.
- [ ] Input/ubah nilai menghasilkan `[OK]` dan terlihat di Rekap Nilai (Menu 6) serta transkrip mahasiswa.
- [ ] `git status` bersih dari `.env` dan file milik anggota tim yang tidak terkait.


# Mini SIAKAD UTB

Aplikasi Sistem Informasi Akademik (SIAKAD) berbasis CLI Python dengan integrasi database **Supabase** (`kelas_kuliah`, `krs_nilai`, `dosen`, dll.) dan pendekatan Pemrograman Berorientasi Objek (PBO). Modul **Dosen & Penilaian** mendukung tampilan tabel jadwal/rekap, pemilihan kelas dengan opsi batal (`0`), serta penyimpanan nilai yang kompatibel dengan skema `krs_nilai`.

## Daftar Anggota Tim
| Nama | NPM | Peran & Fokus Modul | File yang Dikerjakan |
| :--- | :--- | :--- | :--- |
| Devina Kirania | 25552011149 | Lead — Fondasi Sistem, Database & Login | `main.py`, `services/database.py`, `services/siakad.py`, `models/pengguna.py` |
| Indriyani Lestari | 25552011141 | Modul Admin: Master Data & Akun | `models/matakuliah.py`, `models/admin.py` (Menu 1, 2, 3, & 8) |
| Esa Ameliya | 25552011145 | Modul Admin: Akademik & Laporan | `models/kelaskuliah.py`, `models/admin.py` (Menu 4, 5, 6, & 7) |
| Riyanti Agustina | 25552011104 | Modul Mahasiswa, KRS & Transkrip | `models/krs.py`, `models/mahasiswa.py` (Menu 1–8) |
| Azmy Faqih Syahrudin | *(isi NPM)* | Modul Dosen, Penilaian & Docs | `models/nilai.py`, `models/dosen.py` (Menu 1–7), `README.md`, `/docs/` |

## Akun Uji Default
- **Admin / BAAK**: username `admin1` | password `admin123`
- **Dosen**: username `dosen1` | password `dosen123` (NIDN: `04123456`)
- **Mahasiswa**: username `mhs1` | password `mhs123` (NIM: `25552011149`)

## Aturan Konversi Nilai Akhir ke Nilai Huruf
Rumus **Nilai Akhir (NA)**:
- `NA = 0.1 * Kehadiran + 0.2 * Tugas + 0.3 * UTS + 0.4 * UAS`

Konversi nilai akhir ke huruf & bobot:
| Rentang Nilai Akhir | Nilai Huruf | Bobot |
| :--- | :---: | :---: |
| `>= 85` | A | 4.0 |
| `70 - 84.99` | B | 3.0 |
| `55 - 69.99` | C | 2.0 |
| `40 - 54.99` | D | 1.0 |
| `< 40` | E | 0.0 |

## Screenshot Aplikasi
Letakkan gambar di folder `docs/screenshots/` lalu sesuaikan nama filenya:

- **Menu Dosen & Jadwal Mengajar (Tabel Horizontal)**
  ![Menu Dosen dan Jadwal Mengajar] (docsscreenshots/Screenshot 2026-12-23 204304.png)(docsscreenshots/Screenshot 2026-12-28 140631.png)

- **Input/Ubah Nilai & Rekap Nilai Kelas**
  ![Input dan Rekap Nilai](docsscreenshots/Screenshot 2026-12-23 204537.png)(docsscreenshots/Screenshot 2026-12-19 225917.png)

## Cara Menjalankan atau Meng-clone Project
1. **Clone repositori & pindah ke branch kerja**
   ```bash
   git clone [https://github.com/devinakirania/mini-siakad-pbo.git](https://github.com/devinakirania/mini-siakad-pbo.git)
   cd mini-siakad-pbo
   git checkout azmy