from datetime import datetime


class KRS:
    def __init__(self, db):
        self.db = db

    @staticmethod
    def konversi_nilai(nilai_akhir) -> tuple[str, int]:
        if nilai_akhir is None:
            return "-", 0
        na = float(nilai_akhir)
        if na >= 85:
            return "A", 4
        if na >= 70:
            return "B", 3
        if na >= 55:
            return "C", 2
        if na >= 40:
            return "D", 1
        return "E", 0

    @staticmethod
    def _parse_rentang_jam(jam_str: str):
        if not jam_str or "-" not in str(jam_str):
            return None
        try:
            bagian = str(jam_str).split("-")
            mulai_str = bagian[0].strip().replace(".", ":")
            selesai_str = bagian[1].strip().replace(".", ":")
            fmt = "%H:%M:%S" if len(mulai_str.split(":")) == 3 else "%H:%M"
            mulai = datetime.strptime(mulai_str, fmt).time()
            selesai = datetime.strptime(selesai_str, fmt).time()
            if selesai <= mulai:
                return None
            return mulai, selesai
        except ValueError:
            return None

    def _cek_bentrok_jadwal(self, hari_baru: str, jam_baru: str, krs_aktif: list[dict]) -> bool:
        if not hari_baru or not jam_baru:
            return False
        rentang_baru = self._parse_rentang_jam(jam_baru)
        for item in krs_aktif:
            kelas = item.get("kelas_kuliah") or {}
            hari_ada = str(kelas.get("hari", "")).strip().lower()
            jam_ada = str(kelas.get("jam", "")).strip()
            if hari_ada == str(hari_baru).strip().lower():
                rentang_ada = self._parse_rentang_jam(jam_ada)
                if rentang_baru and rentang_ada:
                    mulai_b, selesai_b = rentang_baru
                    mulai_a, selesai_a = rentang_ada
                    if mulai_b < selesai_a and selesai_b > mulai_a:
                        return True
                elif jam_ada and jam_ada.lower() == str(jam_baru).strip().lower():
                    return True
        return False

    def ambil_profil_mahasiswa(self, username: str, nama_fallback: str = ""):
        res = self.db.client.table("mahasiswa").select("*").eq("nim", username).execute().data or []
        if res:
            return res[0]
        res_alt = self.db.client.table("mahasiswa").select("*").eq("username", username).execute().data or []
        if res_alt:
            return res_alt[0]
        return {"nim": username, "nama": nama_fallback, "prodi": "-", "angkatan": "-"}

    def ambil_prodi_mahasiswa(self, nim_atau_username: str) -> str:
        profil = self.ambil_profil_mahasiswa(nim_atau_username)
        prodi = str(profil.get("prodi") or "").strip()
        return prodi if prodi else "-"

    @staticmethod
    def _normalisasi_prodi(prodi: str) -> str:
        return " ".join(str(prodi or "").strip().lower().split())

    @classmethod
    def _prodi_diizinkan(cls, prodi_mk: str, prodi_mhs: str) -> bool:
        mk_norm = cls._normalisasi_prodi(prodi_mk)
        mhs_norm = cls._normalisasi_prodi(prodi_mhs)
        if mk_norm == "umum":
            return True
        if not mhs_norm or mhs_norm == "-":
            return False
        return mk_norm == mhs_norm

    def _selesaikan_nim_terdaftar(self, nim_atau_username: str) -> str | None:
        profil = self.ambil_profil_mahasiswa(nim_atau_username)
        nim_kandidat = str(profil.get("nim") or nim_atau_username).strip()
        if not nim_kandidat:
            return None
        cek = (
            self.db.client.table("mahasiswa")
            .select("nim")
            .eq("nim", nim_kandidat)
            .execute()
            .data
            or []
        )
        if cek:
            return str(cek[0].get("nim") or nim_kandidat).strip()
        return None

    def _query_krs_rows(self, nim: str) -> list[dict]:
        return (
            self.db.client.table("krs_nilai")
            .select(
                "*, kelas_kuliah(id_kelas, nama_kelas, kapasitas, hari, jam, ruangan, "
                "matakuliah(kode_mk, nama_mk, sks, prodi), dosen(nama))"
            )
            .eq("nim", str(nim).strip())
            .execute()
            .data
            or []
        )

    def ambil_krs_mahasiswa(self, nim: str) -> list[dict]:
        rows = self._query_krs_rows(nim)
        if rows:
            return rows
        nim_resolved = self._selesaikan_nim_terdaftar(nim)
        if nim_resolved and str(nim_resolved).strip() != str(nim).strip():
            return self._query_krs_rows(nim_resolved)
        return []

    def hitung_transkrip_dan_ipk(self, nim: str) -> tuple[list[dict], float, int]:
        rows = self.ambil_krs_mahasiswa(nim)
        detail_nilai = []
        total_mutu = 0.0
        total_sks_dinilai = 0

        for row in rows:
            kelas = row.get("kelas_kuliah") or {}
            mk = kelas.get("matakuliah") or {}
            sks = int(mk.get("sks") or 0)

            na_raw = None
            for kolom in ["nilai_akhir", "na", "nilai"]:
                if row.get(kolom) is not None:
                    na_raw = row.get(kolom)
                    break

            huruf, bobot = self.konversi_nilai(na_raw)
            mutu = bobot * sks if na_raw is not None else 0

            if na_raw is not None and sks > 0:
                total_mutu += mutu
                total_sks_dinilai += sks

            detail_nilai.append(
                {
                    "kode_mk": mk.get("kode_mk", "-"),
                    "nama_mk": mk.get("nama_mk", "-"),
                    "nama_kelas": kelas.get("nama_kelas", "-"),
                    "sks": sks,
                    "nilai_akhir": na_raw,
                    "huruf": huruf,
                    "bobot": bobot if na_raw is not None else "-",
                    "mutu": mutu if na_raw is not None else "-",
                }
            )

        ipk = round(total_mutu / total_sks_dinilai, 2) if total_sks_dinilai > 0 else 0.0
        return detail_nilai, ipk, total_sks_dinilai

    def tampilkan_profil(self, username: str, nama_fallback: str = ""):
        profil = self.ambil_profil_mahasiswa(username, nama_fallback)
        _, ipk, _ = self.hitung_transkrip_dan_ipk(str(profil.get("nim", username)))
        batas_sks = 24 if ipk >= 3.25 else 20

        print("\n=== PROFIL MAHASISWA ===")
        print(f"NIM           : {profil.get('nim', username)}")
        print(f"Nama          : {profil.get('nama', nama_fallback)}")
        print(f"Program Studi : {profil.get('prodi', '-')}")
        print(f"Angkatan      : {profil.get('angkatan', '-')}")
        print(f"IPK Saat Ini  : {ipk:.2f}")
        print(f"Batas Maks SKS: {batas_sks} SKS")

    def _ambil_semua_kelas_tersedia(self, keyword: str = "", filter_hari: str = "") -> list[dict]:
        query = self.db.client.table("kelas_kuliah").select(
            "id_kelas, nama_kelas, kapasitas, hari, jam, ruangan, "
            "matakuliah(kode_mk, nama_mk, sks, prodi), dosen(nama)"
        )
        if filter_hari:
            query = query.ilike("hari", f"%{filter_hari}%")
        data = query.execute().data or []
        if keyword:
            kw = keyword.strip().lower()
            data = [
                d
                for d in data
                if kw in str((d.get("matakuliah") or {}).get("kode_mk", "")).lower()
                or kw in str((d.get("matakuliah") or {}).get("nama_mk", "")).lower()
            ]
        return data

    def tampilkan_kelas_tersedia(
        self,
        keyword: str = "",
        filter_hari: str = "",
        nim_atau_username: str | None = None,
        return_semua: bool = False,
    ):
        data = self._ambil_semua_kelas_tersedia(keyword=keyword, filter_hari=filter_hari)
        prodi_mhs = self.ambil_prodi_mahasiswa(nim_atau_username) if nim_atau_username else None

        if prodi_mhs is not None:
            data_tampil = [
                d
                for d in data
                if self._prodi_diizinkan((d.get("matakuliah") or {}).get("prodi", ""), prodi_mhs)
            ]
        else:
            data_tampil = data

        if not data_tampil:
            print("\n[INFO] Tidak ada kelas kuliah yang sesuai.")
            return data if return_semua else []

        semua_krs = self.db.client.table("krs_nilai").select("id_kelas").execute().data or []

        print("\n=== DAFTAR MATA KULIAH & KELAS TERSEDIA ===")
        print(f"{'ID':<5} | {'Kode MK':<9} | {'Nama MK':<24} | {'SKS':<3} | {'Kelas':<8} | {'Jadwal':<22} | {'Sisa':<4}")
        print("-" * 86)
        for k in data_tampil:
            id_k = k.get("id_kelas")
            mk = k.get("matakuliah") or {}
            kapasitas = int(k.get("kapasitas") or 0)
            terisi = sum(1 for r in semua_krs if r.get("id_kelas") == id_k)
            sisa = max(kapasitas - terisi, 0)
            jadwal = f"{k.get('hari', '-')} {k.get('jam', '-')}"
            print(
                f"{str(id_k):<5} | {str(mk.get('kode_mk', '-')):<9} | "
                f"{str(mk.get('nama_mk', '-')):<24} | {int(mk.get('sks') or 0):<3} | "
                f"{str(k.get('nama_kelas', '-')):<8} | {jadwal:<22} | {sisa:<4}"
            )
        return data if return_semua else data_tampil

    def isi_krs(self, nim: str):
        print("\n=== PENGISIAN KRS ===")
        nim_valid = self._selesaikan_nim_terdaftar(nim)
        if not nim_valid:
            print(
                f"[GAGAL] Data mahasiswa dengan NIM/username '{nim}' belum terdaftar di tabel 'mahasiswa'. "
                "Tambahkan data mahasiswa terlebih dahulu di database sebelum mengisi KRS."
            )
            return

        prodi_mhs = self.ambil_prodi_mahasiswa(nim_valid)
        semua_kelas = self._ambil_semua_kelas_tersedia()
        kelas_diizinkan = [
            k
            for k in semua_kelas
            if self._prodi_diizinkan((k.get("matakuliah") or {}).get("prodi", ""), prodi_mhs)
        ]

        if not kelas_diizinkan:
            print(f"\n[INFO] Tidak ada kelas kuliah yang tersedia untuk prodi Anda ({prodi_mhs}).")
            return

        semua_krs = self.db.client.table("krs_nilai").select("id_kelas").execute().data or []
        print("\n=== DAFTAR MATA KULIAH & KELAS TERSEDIA ===")
        print(f"{'ID':<5} | {'Kode MK':<9} | {'Nama MK':<24} | {'SKS':<3} | {'Kelas':<8} | {'Jadwal':<22} | {'Sisa':<4}")
        print("-" * 86)
        for k in kelas_diizinkan:
            id_k = k.get("id_kelas")
            mk = k.get("matakuliah") or {}
            kapasitas = int(k.get("kapasitas") or 0)
            terisi = sum(1 for r in semua_krs if r.get("id_kelas") == id_k)
            sisa = max(kapasitas - terisi, 0)
            jadwal = f"{k.get('hari', '-')} {k.get('jam', '-')}"
            print(
                f"{str(id_k):<5} | {str(mk.get('kode_mk', '-')):<9} | "
                f"{str(mk.get('nama_mk', '-')):<24} | {int(mk.get('sks') or 0):<3} | "
                f"{str(k.get('nama_kelas', '-')):<8} | {jadwal:<22} | {sisa:<4}"
            )

        id_input = input("\nMasukkan ID Kelas yang ingin diambil (atau 0 untuk batal): ").strip()
        if id_input == "0" or not id_input:
            print("[INFO] Pengisian KRS dibatalkan.")
            return

        target_kelas = None
        for k in semua_kelas:
            if str(k.get("id_kelas")) == id_input:
                target_kelas = k
                break

        if not target_kelas:
            print(f"[GAGAL] Kelas dengan ID '{id_input}' tidak ditemukan.")
            return

        mk_baru = target_kelas.get("matakuliah") or {}
        prodi_mk = str(mk_baru.get("prodi") or "-").strip()
        if not self._prodi_diizinkan(prodi_mk, prodi_mhs):
            print(
                f"[GAGAL] Mata kuliah ini khusus untuk prodi {prodi_mk}, "
                f"tidak sesuai dengan prodi Anda ({prodi_mhs})!"
            )
            return

        kode_mk_baru = str(mk_baru.get("kode_mk", "")).strip()
        sks_baru = int(mk_baru.get("sks") or 0)
        kapasitas = int(target_kelas.get("kapasitas") or 0)
        hari_baru = str(target_kelas.get("hari", "")).strip()
        jam_baru = str(target_kelas.get("jam", "")).strip()

        krs_aktif = self.ambil_krs_mahasiswa(nim_valid)

        pendaftar_kelas = (
            self.db.client.table("krs_nilai").select("id_kelas").eq("id_kelas", target_kelas.get("id_kelas")).execute().data
            or []
        )
        if kapasitas > 0 and len(pendaftar_kelas) >= kapasitas:
            print("[GAGAL] Kuota kelas sudah penuh!")
            return

        for item in krs_aktif:
            mk_lama = ((item.get("kelas_kuliah") or {}).get("matakuliah") or {})
            if str(mk_lama.get("kode_mk", "")).strip() == kode_mk_baru and kode_mk_baru:
                print(f"[GAGAL] Mata kuliah '{kode_mk_baru}' sudah ada di KRS Anda!")
                return

        if self._cek_bentrok_jadwal(hari_baru, jam_baru, krs_aktif):
            print(f"[GAGAL] Jadwal bentrok pada {hari_baru} ({jam_baru})!")
            return

        total_sks_aktif = sum(
            int((((item.get("kelas_kuliah") or {}).get("matakuliah") or {}).get("sks")) or 0)
            for item in krs_aktif
        )
        _, ipk, _ = self.hitung_transkrip_dan_ipk(nim_valid)
        batas_sks = 24 if ipk >= 3.25 else 20

        if total_sks_aktif + sks_baru > batas_sks:
            print(
                f"[GAGAL] Melebihi batas SKS! IPK Anda {ipk:.2f} (maks {batas_sks} SKS), "
                f"sedangkan total SKS setelah ditambah {sks_baru} SKS menjadi {total_sks_aktif + sks_baru} SKS."
            )
            return

        payload = {
            "nim": nim_valid,
            "id_kelas": target_kelas.get("id_kelas"),
        }
        self.db.client.table("krs_nilai").insert(payload).execute()
        print(f"[BERHASIL] Mata kuliah '{mk_baru.get('nama_mk', '')}' ({target_kelas.get('nama_kelas', '')}) berhasil ditambahkan ke KRS.")

    def tampilkan_krs_saya(self, nim: str):
        rows = self.ambil_krs_mahasiswa(nim)
        if not rows:
            print("\n[INFO] Anda belum mengambil mata kuliah di KRS.")
            return

        total_sks = 0
        print("\n=== KRS SAYA ===")
        print(f"{'No':<4} | {'Kode MK':<9} | {'Nama MK':<25} | {'SKS':<3} | {'Kelas':<8}")
        print("-" * 60)
        for idx, row in enumerate(rows, start=1):
            kelas = row.get("kelas_kuliah") or {}
            mk = kelas.get("matakuliah") or {}
            sks = int(mk.get("sks") or 0)
            total_sks += sks
            print(
                f"{idx:<4} | {str(mk.get('kode_mk', '-')):<9} | "
                f"{str(mk.get('nama_mk', '-')):<25} | {sks:<3} | {str(kelas.get('nama_kelas', '-')):<8}"
            )
        print(f"Total SKS Diambil: {total_sks}")

    def tampilkan_jadwal_kuliah(self, nim: str):
        rows = self.ambil_krs_mahasiswa(nim)
        if not rows:
            print("\n[INFO] Belum ada jadwal perkuliahan karena KRS masih kosong.")
            return

        urutan_hari = {"senin": 1, "selasa": 2, "rabu": 3, "kamis": 4, "jumat": 5, "sabtu": 6, "minggu": 7}
        rows_terurut = sorted(
            rows,
            key=lambda r: (
                urutan_hari.get(str((r.get("kelas_kuliah") or {}).get("hari", "")).strip().lower(), 99),
                str((r.get("kelas_kuliah") or {}).get("jam", "")),
            ),
        )

        print("\n=== JADWAL PERKULIAHAN ===")
        print(f"{'Hari':<10} | {'Jam':<15} | {'Ruangan':<10} | {'Mata Kuliah':<24} | {'Kelas':<8}")
        print("-" * 78)
        for row in rows_terurut:
            kelas = row.get("kelas_kuliah") or {}
            mk = kelas.get("matakuliah") or {}
            print(
                f"{str(kelas.get('hari', '-')):<10} | {str(kelas.get('jam', '-')):<15} | "
                f"{str(kelas.get('ruangan', '-')):<10} | {str(mk.get('nama_mk', '-')):<24} | "
                f"{str(kelas.get('nama_kelas', '-')):<8}"
            )

    def tampilkan_nilai(self, nim: str):
        detail, _, _ = self.hitung_transkrip_dan_ipk(nim)
        if not detail:
            print("\n[INFO] Belum ada data nilai.")
            return

        print("\n=== NILAI PERKULIAHAN ===")
        print(f"{'Kode MK':<9} | {'Nama MK':<25} | {'Kelas':<8} | {'Nilai Akhir':<11} | {'Huruf':<5}")
        print("-" * 68)
        for item in detail:
            na_tampil = "-" if item["nilai_akhir"] is None else str(item["nilai_akhir"])
            print(
                f"{str(item['kode_mk']):<9} | {str(item['nama_mk']):<25} | "
                f"{str(item['nama_kelas']):<8} | {na_tampil:<11} | {str(item['huruf']):<5}"
            )

    def tampilkan_transkrip_dan_ipk(self, nim: str):
        detail, ipk, total_sks_dinilai = self.hitung_transkrip_dan_ipk(nim)
        if not detail:
            print("\n[INFO] Belum ada data transkrip nilai.")
            return

        print("\n=== TRANSKRIP NILAI & IPK ===")
        print(f"{'Kode MK':<9} | {'Nama MK':<24} | {'SKS':<3} | {'Huruf':<5} | {'Bobot':<5} | {'Mutu':<5}")
        print("-" * 65)
        for item in detail:
            print(
                f"{str(item['kode_mk']):<9} | {str(item['nama_mk']):<24} | "
                f"{item['sks']:<3} | {str(item['huruf']):<5} | {str(item['bobot']):<5} | {str(item['mutu']):<5}"
            )
        print("-" * 65)
        print(f"Total SKS Dinilai : {total_sks_dinilai}")
        print(f"IPK               : {ipk:.2f}")