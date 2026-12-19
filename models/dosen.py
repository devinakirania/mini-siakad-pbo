from models.nilai import hitung_nilai_akhir, konversi_nilai_huruf
from models.pengguna import Pengguna


class Dosen(Pengguna):
    def _table(self, name: str):
        client = getattr(self.db, "client", self.db)
        return client.table(name)

    def _get_nidn(self) -> str:
        if getattr(self, "nidn", None):
            return self.nidn
        # Fallback jika __init__ Pengguna belum menyimpan self.nidn
        resp = (
            self._table("dosen")
            .select("nidn, prodi")
            .eq("username", self.username)
            .execute()
        )
        if resp.data:
            self.nidn = resp.data[0].get("nidn", "")
            self.prodi = resp.data[0].get("prodi", "")
            return self.nidn
        return ""

    def tampilkan_menu(self):
        while True:
            print(f"\n=== MENU DOSEN ({self.nama}) ===")
            print("1. Profil Dosen")
            print("2. Lihat Jadwal Mengajar")
            print("3. Lihat Daftar Mahasiswa")
            print("4. Input Nilai Mahasiswa")
            print("5. Ubah Nilai Mahasiswa")
            print("6. Rekap Nilai Perkuliahan")
            print("7. Ubah Password")
            print("0. Logout")

            pilihan = input("Pilih menu: ").strip()
            if pilihan == "0":
                self.logout()
                break
            elif pilihan == "1":
                self.profil_dosen()
            elif pilihan == "2":
                self.lihat_jadwal_mengajar()
            elif pilihan == "3":
                self.lihat_daftar_mahasiswa()
            elif pilihan == "4":
                self.simpan_nilai_mahasiswa(mode="Input")
            elif pilihan == "5":
                self.simpan_nilai_mahasiswa(mode="Ubah")
            elif pilihan == "6":
                self.rekap_nilai_perkuliahan()
            elif pilihan == "7":
                self.ubah_password()  # Memanggil fungsi dari class induk Pengguna
            else:
                print("\n[PERINGATAN] Pilihan tidak valid! Masukkan angka 0 sampai 7.")

    def profil_dosen(self):
        nidn = self._get_nidn()
        prodi = getattr(self, "prodi", "-")
        print("\n=== PROFIL DOSEN ===")
        print(f"Nama     : {self.nama}")
        print(f"Username : {self.username}")
        print(f"NIDN     : {nidn or '-'}")
        print(f"Prodi    : {prodi or '-'}")

    def lihat_jadwal_mengajar(self):
        nidn = self._get_nidn()
        print("\n=== JADWAL MENGAJAR ===")
        if not nidn:
            print("[INFO] NIDN dosen belum ditemukan di database.")
            return

        rows = []
        # Coba beberapa kandidat kolom relasi dosen agar tahan terhadap perbedaan skema
        for kolom_dosen in ("nidn_dosen", "nidn", "dosen_id", "id_dosen"):
            try:
                resp = (
                    self._table("kelas_kuliah")
                    .select("*")
                    .eq(kolom_dosen, nidn)
                    .execute()
                )
                rows = resp.data or []
                if rows:
                    break
            except Exception:
                continue

        if not rows:
            print("[INFO] Belum ada jadwal mengajar yang cocok atau cek nama kolom kelas_kuliah.")
            return

        for i, row in enumerate(rows, start=1):
            print(f"{i}. {row}")

    def _query_krs_by_kelas(self, id_kelas: str):
        # Prioritaskan method bawaan db jika sudah disediakan tim
        for fn_name in ("dosen_cari_mahasiswa_kelas", "ambil_krs_kelas", "get_krs_kelas"):
            if hasattr(self.db, fn_name):
                try:
                    data = getattr(self.db, fn_name)(id_kelas)
                    if data:
                        return data
                except Exception:
                    pass

        for tabel in ("krs_nilai", "krs", "nilai"):
            for kolom_kelas in ("id_kelas", "kelas_id", "kode_kelas", "id"):
                try:
                    resp = (
                        self._table(tabel)
                        .select("*")
                        .eq(kolom_kelas, id_kelas)
                        .execute()
                    )
                    rows = resp.data or []
                    if rows:
                        return rows
                except Exception:
                    continue
        return []

    def lihat_daftar_mahasiswa(self):
        id_kelas = input("Masukkan ID Kelas: ").strip()
        print("\n=== DAFTAR MAHASISWA DI KELAS ===")
        rows = self._query_krs_by_kelas(id_kelas)
        if not rows:
            print("[INFO] Tidak ada data mahasiswa / cek nama tabel atau ID kelas.")
            return
        for i, row in enumerate(rows, start=1):
            print(f"{i}. {row}")

    def simpan_nilai_mahasiswa(self, mode: str = "Input"):
        print(f"\n=== {mode.upper()} NILAI MAHASISWA ===")
        try:
            krs_id = input("Masukkan ID KRS/Nilai : ").strip()
            kehadiran = float(input("Kehadiran (0-100)     : ").strip())
            tugas = float(input("Tugas (0-100)         : ").strip())
            uts = float(input("UTS (0-100)           : ").strip())
            uas = float(input("UAS (0-100)           : ").strip())

            na = hitung_nilai_akhir(kehadiran, tugas, uts, uas)
            huruf, bobot = konversi_nilai_huruf(na)

            payload = {
                "kehadiran": kehadiran,
                "tugas": tugas,
                "uts": uts,
                "uas": uas,
                "nilai_akhir": na,
                "nilai_huruf": huruf,
            }

            updated = False
            errors = []

            def _coba_update(filters: dict, label: str) -> bool:
                nonlocal updated
                curr_payload = dict(payload)
                for _ in range(3):
                    try:
                        q = self._table("krs_nilai").update(curr_payload)
                        for col, val in filters.items():
                            q = q.eq(col, val)
                        res = q.execute()
                        if res.data:
                            print(
                                f"[OK] {mode} nilai berhasil di {label} "
                                f"| NA: {na} | Huruf: {huruf} | Bobot: {bobot}"
                            )
                            updated = True
                            return True
                        errors.append(f"{label}: 0 baris terupdate")
                        return False
                    except Exception as exc:
                        msg = str(exc)
                        if "PGRST204" in msg and "nilai_huruf" in curr_payload and "nilai_huruf" in msg:
                            curr_payload.pop("nilai_huruf", None)
                            continue
                        if "PGRST204" in msg and "nilai_akhir" in curr_payload and "nilai_akhir" in msg:
                            curr_payload.pop("nilai_akhir", None)
                            continue
                        errors.append(f"{label}: {exc}")
                        return False
                return False

            if krs_id:
                krs_key = int(krs_id) if krs_id.isdigit() else krs_id
                for kolom_pk in ("id_krs", "id_nilai", "krs_id", "id"):
                    if _coba_update({kolom_pk: krs_key}, f"krs_nilai.{kolom_pk}={krs_key}"):
                        break

            if not updated:
                nim_input = input("Fallback NIM mahasiswa (kosongkan jika skip): ").strip()
                id_kelas_input = input("Fallback ID Kelas (kosongkan jika skip)  : ").strip()
                if nim_input and id_kelas_input:
                    kelas_key = int(id_kelas_input) if id_kelas_input.isdigit() else id_kelas_input
                    _coba_update(
                        {"nim": nim_input, "id_kelas": kelas_key},
                        f"krs_nilai(nim={nim_input}, id_kelas={kelas_key})",
                    )

            if not updated:
                print(
                    "[PERINGATAN] Baris tidak terupdate di krs_nilai; "
                    "cek ID baris, RLS policy UPDATE di Supabase, atau kolom tabel."
                )
                if errors:
                    print(f"Detail: {errors[-1]}")
        except ValueError as e:
            print(f"[PERINGATAN] Input tidak valid: {e}")
        except Exception as e:
            print(f"[GAGAL] Terjadi kesalahan saat menyimpan nilai: {e}")
            
    def rekap_nilai_perkuliahan(self):
        id_kelas = input("Masukkan ID Kelas: ").strip()
        print("\n=== REKAP NILAI PERKULIAHAN ===")
        rows = self._query_krs_by_kelas(id_kelas)
        if not rows:
            print("[INFO] Belum ada data nilai untuk kelas tersebut.")
            return
        for i, row in enumerate(rows, start=1):
            print(f"{i}. {row}")
        nilai_list = [
            float(r["nilai_akhir"])
            for r in rows
            if r.get("nilai_akhir") is not None
        ]
        if nilai_list:
            print(f"Rata-rata NA kelas: {sum(nilai_list) / len(nilai_list):.2f}")