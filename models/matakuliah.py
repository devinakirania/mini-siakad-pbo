PILIHAN_PRODI = {
    "1": "Teknik Informatika",
    "2": "Teknik Industri",
    "3": "UMUM",
}

class MataKuliah:
    def __init__(self, db):
        self.db = db

    def _pilih_prodi(self, wajib: bool = True, default_prodi: str | None = None) -> str | None:
        while True:
            print("\nPilih Prodi:")
            for key, nama in PILIHAN_PRODI.items():
                print(f"  {key}. {nama}")
            if not wajib:
                label = default_prodi if default_prodi else "tetap"
                print(f"  0. Tidak diubah ({label})")

            pilih = input("Masukkan pilihan angka: ").strip()
            if not wajib and pilih == "0":
                return None
            if pilih in PILIHAN_PRODI:
                return PILIHAN_PRODI[pilih]
            print("[PERINGATAN] Pilihan tidak valid. Masukkan angka sesuai daftar.")
            
    def tampilkan_semua(self, keyword: str = ""):
        try:
            query = self.db.client.table("matakuliah").select("*").order("kode_mk")
            data = query.execute().data or []

            if keyword:
                kata = keyword.lower()
                data = [
                    item for item in data
                    if kata in str(item.get("kode_mk", "")).lower()
                    or kata in str(item.get("nama_mk", "")).lower()
                    or kata in str(item.get("prodi", "")).lower()
                ]

            if not data:
                print("\n[INFO] Belum ada data mata kuliah yang cocok.")
                return []

            print("\n=== DAFTAR MATA KULIAH ===")
            print(f"{'No':<4} | {'Kode MK':<12} | {'Nama Mata Kuliah':<32} | {'Prodi':<20} | {'SKS':<4}")
            print("-" * 82)
            for idx, mk in enumerate(data, start=1):
                print(
                    f"{idx:<4} | {str(mk.get('kode_mk', '')):<12} | "
                    f"{str(mk.get('nama_mk', '')):<32} | {str(mk.get('prodi', '')):<20} | "
                    f"{str(mk.get('sks', '')):<4}"
                )
            return data
        except Exception as e:
            print(f"[ERROR] Gagal mengambil data mata kuliah: {e}")
            return []

    def tambah(self):
        print("\n=== TAMBAH MATA KULIAH ===")
        kode_mk = input("Kode MK     : ").strip().upper()
        nama_mk = input("Nama MK     : ").strip()
        sks_raw = input("Jumlah SKS  : ").strip()
        prodi = self._pilih_prodi(wajib=True)

        if not kode_mk or not nama_mk or not prodi:
            print("[GAGAL] Kode MK, Nama MK, dan Prodi tidak boleh kosong!")
            return

        try:
            sks = int(sks_raw)
            if sks <= 0 or sks > 8:
                print("[GAGAL] SKS harus berupa angka positif (1–8)!")
                return
        except ValueError:
            print("[GAGAL] SKS harus berupa angka bulat!")
            return

        try:
            cek = self.db.client.table("matakuliah").select("kode_mk").eq("kode_mk", kode_mk).execute().data
            if cek:
                print(f"[GAGAL] Kode MK '{kode_mk}' sudah terdaftar!")
                return

            payload = {
                "kode_mk": kode_mk,
                "nama_mk": nama_mk,
                "sks": sks,
                "prodi": prodi,
            }
            self.db.client.table("matakuliah").insert(payload).execute()
            print(f"[BERHASIL] Mata kuliah '{kode_mk} - {nama_mk}' ({sks} SKS) ditambahkan.")
        except Exception as e:
            print(f"[ERROR] Gagal menambah mata kuliah: {e}")

    def ubah(self):
        print("\n=== UBAH DATA MATA KULIAH ===")
        if not self.tampilkan_semua():
            return

        kode_mk = input("\nMasukkan Kode MK yang akan diubah: ").strip().upper()
        if not kode_mk:
            print("[GAGAL] Kode MK tidak boleh kosong!")
            return

        try:
            cek = self.db.client.table("matakuliah").select("*").eq("kode_mk", kode_mk).execute().data
            if not cek:
                print(f"[GAGAL] Mata kuliah dengan kode '{kode_mk}' tidak ditemukan.")
                return

            mk_lama = cek[0]
            prodi_lama = mk_lama.get("prodi", "")
            print(
                f"Data saat ini -> Nama: {mk_lama.get('nama_mk')} | "
                f"Prodi: {prodi_lama} | SKS: {mk_lama.get('sks')}"
            )
            nama_baru = input("Nama MK baru (kosongkan jika tidak diubah): ").strip()
            prodi_baru = self._pilih_prodi(wajib=False, default_prodi=prodi_lama)
            sks_baru_raw = input("SKS baru (kosongkan jika tidak diubah)    : ").strip()

            update_data = {}
            if nama_baru:
                update_data["nama_mk"] = nama_baru
            if prodi_baru:
                update_data["prodi"] = prodi_baru
            if sks_baru_raw:
                try:
                    sks_baru = int(sks_baru_raw)
                    if sks_baru <= 0 or sks_baru > 8:
                        print("[GAGAL] SKS harus antara 1 sampai 8!")
                        return
                    update_data["sks"] = sks_baru
                except ValueError:
                    print("[GAGAL] SKS baru harus berupa angka bulat!")
                    return

            if not update_data:
                print("[INFO] Tidak ada perubahan data.")
                return

            self.db.client.table("matakuliah").update(update_data).eq("kode_mk", kode_mk).execute()
            print(f"[BERHASIL] Data mata kuliah '{kode_mk}' diperbarui.")
        except Exception as e:
            print(f"[ERROR] Gagal mengubah mata kuliah: {e}")

    def hapus(self):
        print("\n=== HAPUS DATA MATA KULIAH ===")
        if not self.tampilkan_semua():
            return

        kode_mk = input("\nMasukkan Kode MK yang akan dihapus: ").strip().upper()
        if not kode_mk:
            print("[GAGAL] Kode MK tidak boleh kosong!")
            return

        try:
            cek = self.db.client.table("matakuliah").select("kode_mk, nama_mk").eq("kode_mk", kode_mk).execute().data
            if not cek:
                print(f"[GAGAL] Mata kuliah dengan kode '{kode_mk}' tidak ditemukan.")
                return

            konfirmasi = input(f"Yakin hapus '{kode_mk} - {cek[0].get('nama_mk')}'? (y/n): ").strip().lower()
            if konfirmasi != "y":
                print("[INFO] Penghapusan dibatalkan.")
                return

            self.db.client.table("matakuliah").delete().eq("kode_mk", kode_mk).execute()
            print(f"[BERHASIL] Mata kuliah '{kode_mk}' dihapus.")
        except Exception as e:
            print(f"[ERROR] Gagal menghapus mata kuliah (mungkin masih dipakai di kelas/KRS): {e}")

    def menu(self):
        while True:
            print("\n--- KELOLA MATA KULIAH ---")
            print("1. Lihat / Cari Mata Kuliah")
            print("2. Tambah Mata Kuliah")
            print("3. Ubah Mata Kuliah")
            print("4. Hapus Mata Kuliah")
            print("0. Kembali ke Menu Admin")
            pilih = input("Pilih aksi: ").strip()

            if pilih == "1":
                kw = input("Kata kunci kode/nama MK (kosongkan untuk semua): ").strip()
                self.tampilkan_semua(keyword=kw)
            elif pilih == "2":
                self.tambah()
            elif pilih == "3":
                self.ubah()
            elif pilih == "4":
                self.hapus()
            elif pilih == "0":
                break
            else:
                print("[PERINGATAN] Pilihan tidak valid.")
