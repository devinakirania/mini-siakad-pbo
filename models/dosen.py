from models.nilai import hitung_nilai_akhir, konversi_nilai_huruf
from models.pengguna import Pengguna


class Dosen(Pengguna):
    def _table(self, name: str):
        client = getattr(self.db, "client", self.db)
        return client.table(name)

    def _get_nidn(self) -> str:
        if getattr(self, "nidn", None):
            return self.nidn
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

    @staticmethod
    def _nilai_atau_strip(val) -> str:
        if val is None:
            return "-"
        teks = str(val).strip()
        return teks if teks else "-"

    def _query_jadwal_dosen(self) -> list[dict]:
        nidn = self._get_nidn()
        if not nidn:
            return []
        for kolom_dosen in ("nidn_dosen", "nidn", "dosen_id", "id_dosen"):
            try:
                resp = (
                    self._table("kelas_kuliah")
                    .select("*, matakuliah(kode_mk, nama_mk)")
                    .eq(kolom_dosen, nidn)
                    .execute()
                )
                rows = resp.data or []
                if rows:
                    for r in rows:
                        mk = r.get("matakuliah") or {}
                        if isinstance(mk, dict):
                            r.setdefault("kode_mk", mk.get("kode_mk"))
                            r["nama_mk"] = mk.get("nama_mk") or "-"
                    return rows
            except Exception:
                try:
                    resp = (
                        self._table("kelas_kuliah")
                        .select("*")
                        .eq(kolom_dosen, nidn)
                        .execute()
                    )
                    rows = resp.data or []
                    if rows:
                        return rows
                except Exception:
                    continue
        return []

    def _tampilkan_tabel_kelas(self, rows: list[dict], judul: str = "=== DAFTAR KELAS YANG DIAMPU ==="):
        print(f"\n{judul}", flush=True)
        if not rows:
            print("[INFO] Belum ada kelas yang diampu.", flush=True)
            return
        print(
            f"{'ID':<4} | {'Kode MK':<8} | {'Kelas':<12} | {'Kap':<4} | "
            f"{'Hari':<8} | {'Jam':<13} | {'Ruangan':<8}",
            flush=True,
        )
        print("-" * 74, flush=True)
        for r in rows:
            print(
                f"{self._nilai_atau_strip(r.get('id_kelas')):<4} | "
                f"{self._nilai_atau_strip(r.get('kode_mk')):<8} | "
                f"{self._nilai_atau_strip(r.get('nama_kelas')):<12} | "
                f"{self._nilai_atau_strip(r.get('kapasitas')):<4} | "
                f"{self._nilai_atau_strip(r.get('hari')):<8} | "
                f"{self._nilai_atau_strip(r.get('jam')):<13} | "
                f"{self._nilai_atau_strip(r.get('ruangan')):<8}",
                flush=True,
            )

    def _pilih_id_kelas_dosen(self) -> str | None:
        nidn = self._get_nidn()
        if not nidn:
            print("\n[INFO] NIDN dosen belum ditemukan di database.", flush=True)
            return None
        kelas_rows = self._query_jadwal_dosen()
        self._tampilkan_tabel_kelas(kelas_rows)
        if not kelas_rows:
            return None
        id_kelas = input("Masukkan ID Kelas (0 untuk batal): ").strip()
        if id_kelas == "0" or not id_kelas:
            print("[INFO] Dibatalkan.", flush=True)
            return None
        return id_kelas

    def _tampilkan_tabel_mahasiswa(self, rows: list[dict], judul: str = "=== DAFTAR MAHASISWA DI KELAS ==="):
        print(f"\n{judul}", flush=True)
        if not rows:
            print("[INFO] Tidak ada data mahasiswa / cek nama tabel atau ID kelas.", flush=True)
            return
        print(
            f"{'No':<3} | {'ID KRS':<6} | {'NIM':<13} | {'Hadir':<5} | "
            f"{'Tugas':<5} | {'UTS':<5} | {'UAS':<5} | {'NA':<6} | {'Huruf':<5}",
            flush=True,
        )
        print("-" * 78, flush=True)
        for i, r in enumerate(rows, start=1):
            print(
                f"{i:<3} | "
                f"{self._nilai_atau_strip(r.get('id_krs')):<6} | "
                f"{self._nilai_atau_strip(r.get('nim')):<13} | "
                f"{self._nilai_atau_strip(r.get('kehadiran')):<5} | "
                f"{self._nilai_atau_strip(r.get('tugas')):<5} | "
                f"{self._nilai_atau_strip(r.get('uts')):<5} | "
                f"{self._nilai_atau_strip(r.get('uas')):<5} | "
                f"{self._nilai_atau_strip(r.get('nilai_akhir')):<6} | "
                f"{self._nilai_atau_strip(r.get('nilai_huruf')):<5}",
                flush=True,
            )

    def tampilkan_menu(self):
        while True:
            print(
                f"\n=== MENU DOSEN ({self.nama}) ===\n"
                "1. Profil Dosen\n"
                "2. Lihat Jadwal Mengajar\n"
                "3. Lihat Daftar Mahasiswa\n"
                "4. Input Nilai Mahasiswa\n"
                "5. Ubah Nilai Mahasiswa\n"
                "6. Rekap Nilai Perkuliahan\n"
                "7. Ubah Password\n"
                "0. Logout",
                flush=True,
            )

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
                self.ubah_password()
            else:
                print("\n[PERINGATAN] Pilihan tidak valid! Masukkan angka 0 sampai 7.", flush=True)

    def profil_dosen(self):
        nidn = self._get_nidn()
        prodi = getattr(self, "prodi", "-")
        print("\n=== PROFIL DOSEN ===", flush=True)
        print(f"Nama     : {self.nama}")
        print(f"Username : {self.username}")
        print(f"NIDN     : {nidn or '-'}")
        print(f"Prodi    : {prodi or '-'}")

    def lihat_jadwal_mengajar(self, cetak: bool = True) -> list[dict]:
        nidn = self._get_nidn()
        if not nidn:
            if cetak:
                print("\n=== JADWAL MENGAJAR ===", flush=True)
                print("[INFO] NIDN dosen belum ditemukan di database.", flush=True)
            return []
        rows = self._query_jadwal_dosen()
        if cetak:
            self._tampilkan_tabel_kelas(rows, judul="=== JADWAL MENGAJAR ===")
            if not rows:
                print("[INFO] Belum ada jadwal mengajar yang cocok atau cek nama kolom kelas_kuliah.", flush=True)
        return rows

    def _query_krs_by_kelas(self, id_kelas: str):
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
        id_kelas = self._pilih_id_kelas_dosen()
        if not id_kelas:
            return
        rows = self._query_krs_by_kelas(id_kelas)
        self._tampilkan_tabel_mahasiswa(rows)

    def simpan_nilai_mahasiswa(self, mode: str = "Input"):
        print(f"\n=== {mode.upper()} NILAI MAHASISWA ===", flush=True)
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
                                f"| NA: {na} | Huruf: {huruf} | Bobot: {bobot}",
                                flush=True,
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
                    "cek ID baris, RLS policy UPDATE di Supabase, atau kolom tabel.",
                    flush=True,
                )
                if errors:
                    print(f"Detail: {errors[-1]}", flush=True)
        except ValueError as e:
            print(f"[PERINGATAN] Input tidak valid: {e}", flush=True)
        except Exception as e:
            print(f"[GAGAL] Terjadi kesalahan saat menyimpan nilai: {e}", flush=True)

    def rekap_nilai_perkuliahan(self):
        id_kelas = self._pilih_id_kelas_dosen()
        if not id_kelas:
            return
        rows = self._query_krs_by_kelas(id_kelas)
        self._tampilkan_tabel_mahasiswa(rows, judul="=== REKAP NILAI PERKULIAHAN ===")
        if not rows:
            return
        nilai_list = [
            float(r["nilai_akhir"])
            for r in rows
            if r.get("nilai_akhir") is not None
        ]
        if nilai_list:
            print(f"Rata-rata NA kelas: {sum(nilai_list) / len(nilai_list):.2f}", flush=True)