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


