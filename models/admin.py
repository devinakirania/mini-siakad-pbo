from models.pengguna import Pengguna
from models.matakuliah import MataKuliah


class Admin(Pengguna):
    def __init__(self, username: str, password: str, nama: str, role: str, db):
        super().__init__(username, password, nama, role, db)
        self.mk_service = MataKuliah(self.db)

    def _cari_mahasiswa(self, keyword: str = "", filter_prodi: str = ""):
        if hasattr(self.db, "admin_cari_mahasiswa"):
            return self.db.admin_cari_mahasiswa(keyword=keyword, filter_prodi=filter_prodi)
        query = self.db.client.table("mahasiswa").select("*")
        if keyword:
            query = query.or_(f"nim.ilike.%{keyword}%,nama.ilike.%{keyword}%")
        if filter_prodi:
            query = query.ilike("prodi", f"%{filter_prodi}%")
        return query.execute().data or []

    def _cari_dosen(self, keyword: str = "", filter_prodi: str = ""):
        if hasattr(self.db, "admin_cari_dosen"):
            return self.db.admin_cari_dosen(keyword=keyword, filter_prodi=filter_prodi)
        query = self.db.client.table("dosen").select("*")
        if keyword:
            query = query.or_(f"nidn.ilike.%{keyword}%,nama.ilike.%{keyword}%")
        if filter_prodi:
            query = query.ilike("prodi", f"%{filter_prodi}%")
        return query.execute().data or []

    def _buat_akun_user(self, username: str, password: str, nama: str, role: str):
        cek_user = self.db.client.table("users").select("username").eq("username", username).execute().data
        if cek_user:
            raise ValueError(f"Username '{username}' sudah terdaftar di tabel users.")
        payload_user = {
            "username": username,
            "password": password,
            "nama": nama,
            "role": role,
        }
        self.db.client.table("users").insert(payload_user).execute()

    # --- MENU 1: KELOLA DATA MAHASISWA ---
    def _tampilkan_mahasiswa(self, keyword: str = "", filter_prodi: str = ""):
        try:
            data = self._cari_mahasiswa(keyword=keyword, filter_prodi=filter_prodi)
            if not data:
                print("\n[INFO] Tidak ada data mahasiswa yang ditemukan.")
                return []

            print("\n=== DATA MAHASISWA ===")
            print(f"{'No':<4} | {'NIM':<15} | {'Nama':<25} | {'Prodi':<22} | {'Angkatan':<8}")
            print("-" * 84)
            for idx, mhs in enumerate(data, start=1):
                print(
                    f"{idx:<4} | {str(mhs.get('nim', '')):<15} | "
                    f"{str(mhs.get('nama', '')):<25} | {str(mhs.get('prodi', '')):<22} | "
                    f"{str(mhs.get('angkatan', '')):<8}"
                )
            return data
        except Exception as e:
            print(f"[ERROR] Gagal menampilkan data mahasiswa: {e}")
            return []

    def _tambah_mahasiswa(self):
        print("\n=== TAMBAH DATA MAHASISWA ===")
        nim = input("NIM               : ").strip()
        nama = input("Nama Lengkap      : ").strip()
        prodi = input("Program Studi     : ").strip()
        angkatan_raw = input("Angkatan (contoh 2025): ").strip()
        password_awal = input("Password akun (kosongkan = samakan dengan NIM): ").strip()

        if not nim or not nama or not prodi or not angkatan_raw:
            print("[GAGAL] NIM, Nama, Prodi, dan Angkatan wajib diisi!")
            return

        try:
            angkatan = int(angkatan_raw)
        except ValueError:
            print("[GAGAL] Angkatan harus berupa angka tahun!")
            return

        password_final = password_awal if password_awal else nim
        akun_dibuat = False

        try:
            cek_mhs = self.db.client.table("mahasiswa").select("nim").eq("nim", nim).execute().data
            if cek_mhs:
                print(f"[GAGAL] NIM '{nim}' sudah terdaftar!")
                return

            self._buat_akun_user(username=nim, password=password_final, nama=nama, role="mahasiswa")
            akun_dibuat = True

            payload_mhs = {
                "nim": nim,
                "nama": nama,
                "prodi": prodi,
                "angkatan": angkatan,
            }
            self.db.client.table("mahasiswa").insert(payload_mhs).execute()
            print(f"[BERHASIL] Mahasiswa '{nama}' ({nim}) tersimpan & akun login dibuat (role: mahasiswa).")
        except Exception as e:
            if akun_dibuat:
                try:
                    self.db.client.table("users").delete().eq("username", nim).execute()
                except Exception:
                    pass
            print(f"[ERROR] Gagal menambah data mahasiswa: {e}")

    def _ubah_mahasiswa(self):
        print("\n=== UBAH DATA MAHASISWA ===")
        if not self._tampilkan_mahasiswa():
            return

        nim = input("\nMasukkan NIM mahasiswa yang akan diubah: ").strip()
        if not nim:
            print("[GAGAL] NIM tidak boleh kosong!")
            return

        try:
            cek = self.db.client.table("mahasiswa").select("*").eq("nim", nim).execute().data
            if not cek:
                print(f"[GAGAL] Mahasiswa dengan NIM '{nim}' tidak ditemukan.")
                return

            mhs_lama = cek[0]
            print(
                f"Saat ini -> Nama: {mhs_lama.get('nama')} | Prodi: {mhs_lama.get('prodi')} "
                f"| Angkatan: {mhs_lama.get('angkatan')}"
            )
            nama_baru = input("Nama baru (kosongkan jika tetap)    : ").strip()
            prodi_baru = input("Prodi baru (kosongkan jika tetap)   : ").strip()
            angkatan_baru_raw = input("Angkatan baru (kosongkan jika tetap): ").strip()

            update_mhs = {}
            if nama_baru:
                update_mhs["nama"] = nama_baru
            if prodi_baru:
                update_mhs["prodi"] = prodi_baru
            if angkatan_baru_raw:
                try:
                    update_mhs["angkatan"] = int(angkatan_baru_raw)
                except ValueError:
                    print("[GAGAL] Angkatan harus berupa angka!")
                    return

            if not update_mhs:
                print("[INFO] Tidak ada perubahan data.")
                return

            self.db.client.table("mahasiswa").update(update_mhs).eq("nim", nim).execute()
            if nama_baru:
                self.db.client.table("users").update({"nama": nama_baru}).eq("username", nim).execute()
            print(f"[BERHASIL] Data mahasiswa NIM '{nim}' diperbarui.")
        except Exception as e:
            print(f"[ERROR] Gagal mengubah data mahasiswa: {e}")

    def _hapus_mahasiswa(self):
        print("\n=== HAPUS DATA MAHASISWA ===")
        if not self._tampilkan_mahasiswa():
            return

        nim = input("\nMasukkan NIM mahasiswa yang akan dihapus: ").strip()
        if not nim:
            print("[GAGAL] NIM tidak boleh kosong!")
            return

        try:
            cek = self.db.client.table("mahasiswa").select("nim, nama").eq("nim", nim).execute().data
            if not cek:
                print(f"[GAGAL] Mahasiswa dengan NIM '{nim}' tidak ditemukan.")
                return

            konfirmasi = input(f"Hapus mahasiswa '{nim} - {cek[0].get('nama')}' beserta akun loginnya? (y/n): ").strip().lower()
            if konfirmasi != "y":
                print("[INFO] Penghapusan dibatalkan.")
                return

            self.db.client.table("mahasiswa").delete().eq("nim", nim).execute()
            self.db.client.table("users").delete().eq("username", nim).eq("role", "mahasiswa").execute()
            print(f"[BERHASIL] Data mahasiswa '{nim}' dan akun loginnya dihapus.")
        except Exception as e:
            print(f"[ERROR] Gagal menghapus mahasiswa (mungkin masih memiliki data KRS/nilai): {e}")

    def kelola_mahasiswa(self):
        while True:
            print("\n--- KELOLA DATA MAHASISWA ---")
            print("1. Lihat / Cari Mahasiswa")
            print("2. Tambah Mahasiswa (+ Akun Login)")
            print("3. Ubah Data Mahasiswa")
            print("4. Hapus Data Mahasiswa")
            print("0. Kembali ke Menu Admin")
            pilih = input("Pilih aksi: ").strip()

            if pilih == "1":
                kw = input("Cari NIM/Nama (kosongkan untuk semua): ").strip()
                pr = input("Filter Prodi (kosongkan untuk semua) : ").strip()
                self._tampilkan_mahasiswa(keyword=kw, filter_prodi=pr)
            elif pilih == "2":
                self._tambah_mahasiswa()
            elif pilih == "3":
                self._ubah_mahasiswa()
            elif pilih == "4":
                self._hapus_mahasiswa()
            elif pilih == "0":
                break
            else:
                print("[PERINGATAN] Pilihan tidak valid.")

    # --- MENU 2: KELOLA DATA DOSEN ---
    def _tampilkan_dosen(self, keyword: str = "", filter_prodi: str = ""):
        try:
            data = self._cari_dosen(keyword=keyword, filter_prodi=filter_prodi)
            if not data:
                print("\n[INFO] Tidak ada data dosen yang ditemukan.")
                return []

            print("\n=== DATA DOSEN ===")
            print(f"{'No':<4} | {'NIDN':<15} | {'Nama':<28} | {'Prodi':<25}")
            print("-" * 80)
            for idx, dsn in enumerate(data, start=1):
                print(
                    f"{idx:<4} | {str(dsn.get('nidn', '')):<15} | "
                    f"{str(dsn.get('nama', '')):<28} | {str(dsn.get('prodi', '')):<25}"
                )
            return data
        except Exception as e:
            print(f"[ERROR] Gagal menampilkan data dosen: {e}")
            return []

    def _tambah_dosen(self):
        print("\n=== TAMBAH DATA DOSEN ===")
        nidn = input("NIDN          : ").strip()
        nama = input("Nama Lengkap  : ").strip()
        prodi = input("Program Studi : ").strip()
        password_awal = input("Password akun (kosongkan = samakan dengan NIDN): ").strip()

        if not nidn or not nama or not prodi:
            print("[GAGAL] NIDN, Nama, dan Prodi wajib diisi!")
            return

        password_final = password_awal if password_awal else nidn
        akun_dibuat = False

        try:
            cek_dsn = self.db.client.table("dosen").select("nidn").eq("nidn", nidn).execute().data
            if cek_dsn:
                print(f"[GAGAL] NIDN '{nidn}' sudah terdaftar!")
                return

            self._buat_akun_user(username=nidn, password=password_final, nama=nama, role="dosen")
            akun_dibuat = True

            payload_dsn = {
                "nidn": nidn,
                "nama": nama,
                "prodi": prodi,
            }
            self.db.client.table("dosen").insert(payload_dsn).execute()
            print(f"[BERHASIL] Dosen '{nama}' ({nidn}) tersimpan & akun login dibuat (role: dosen).")
        except Exception as e:
            if akun_dibuat:
                try:
                    self.db.client.table("users").delete().eq("username", nidn).execute()
                except Exception:
                    pass
            print(f"[ERROR] Gagal menambah data dosen: {e}")

    def _ubah_dosen(self):
        print("\n=== UBAH DATA DOSEN ===")
        if not self._tampilkan_dosen():
            return

        nidn = input("\nMasukkan NIDN dosen yang akan diubah: ").strip()
        if not nidn:
            print("[GAGAL] NIDN tidak boleh kosong!")
            return

        try:
            cek = self.db.client.table("dosen").select("*").eq("nidn", nidn).execute().data
            if not cek:
                print(f"[GAGAL] Dosen dengan NIDN '{nidn}' tidak ditemukan.")
                return

            dsn_lama = cek[0]
            print(f"Saat ini -> Nama: {dsn_lama.get('nama')} | Prodi: {dsn_lama.get('prodi')}")
            nama_baru = input("Nama baru (kosongkan jika tetap) : ").strip()
            prodi_baru = input("Prodi baru (kosongkan jika tetap): ").strip()

            update_dsn = {}
            if nama_baru:
                update_dsn["nama"] = nama_baru
            if prodi_baru:
                update_dsn["prodi"] = prodi_baru

            if not update_dsn:
                print("[INFO] Tidak ada perubahan data.")
                return

            self.db.client.table("dosen").update(update_dsn).eq("nidn", nidn).execute()
            if nama_baru:
                self.db.client.table("users").update({"nama": nama_baru}).eq("username", nidn).execute()
            print(f"[BERHASIL] Data dosen NIDN '{nidn}' diperbarui.")
        except Exception as e:
            print(f"[ERROR] Gagal mengubah data dosen: {e}")

    def _hapus_dosen(self):
        print("\n=== HAPUS DATA DOSEN ===")
        if not self._tampilkan_dosen():
            return

        nidn = input("\nMasukkan NIDN dosen yang akan dihapus: ").strip()
        if not nidn:
            print("[GAGAL] NIDN tidak boleh kosong!")
            return

        try:
            cek = self.db.client.table("dosen").select("nidn, nama").eq("nidn", nidn).execute().data
            if not cek:
                print(f"[GAGAL] Dosen dengan NIDN '{nidn}' tidak ditemukan.")
                return

            konfirmasi = input(f"Hapus dosen '{nidn} - {cek[0].get('nama')}' beserta akun loginnya? (y/n): ").strip().lower()
            if konfirmasi != "y":
                print("[INFO] Penghapusan dibatalkan.")
                return

            self.db.client.table("dosen").delete().eq("nidn", nidn).execute()
            self.db.client.table("users").delete().eq("username", nidn).eq("role", "dosen").execute()
            print(f"[BERHASIL] Data dosen '{nidn}' dan akun loginnya dihapus.")
        except Exception as e:
            print(f"[ERROR] Gagal menghapus dosen (mungkin masih mengajar kelas kuliah): {e}")

    def kelola_dosen(self):
        while True:
            print("\n--- KELOLA DATA DOSEN ---")
            print("1. Lihat / Cari Dosen")
            print("2. Tambah Dosen (+ Akun Login)")
            print("3. Ubah Data Dosen")
            print("4. Hapus Data Dosen")
            print("0. Kembali ke Menu Admin")
            pilih = input("Pilih aksi: ").strip()

            if pilih == "1":
                kw = input("Cari NIDN/Nama (kosongkan untuk semua): ").strip()
                pr = input("Filter Prodi (kosongkan untuk semua) : ").strip()
                self._tampilkan_dosen(keyword=kw, filter_prodi=pr)
            elif pilih == "2":
                self._tambah_dosen()
            elif pilih == "3":
                self._ubah_dosen()
            elif pilih == "4":
                self._hapus_dosen()
            elif pilih == "0":
                break
            else:
                print("[PERINGATAN] Pilihan tidak valid.")

    # --- MENU 8: RESET PASSWORD PENGGUNA ---
    def reset_password_pengguna(self):
        print("\n=== RESET PASSWORD PENGGUNA ===")
        target_user = input("Masukkan username pengguna yang akan direset passwordnya: ").strip()

        try:
            cek = (
                self.db.client.table("users")
                .select("username,nama,role,password")
                .eq("username", target_user)
                .execute()
                .data
            )

            if not cek:
                print(f"[GAGAL] Username '{target_user}' tidak ditemukan di sistem.")
                return

            user_info = cek[0]
            print(f"Ditemukan: {user_info['nama']} (Role: {user_info['role']})")
            pass_reset = input("Masukkan password baru sementara: ").strip()

            if not pass_reset:
                print("[GAGAL] Password baru tidak boleh kosong!")
                return

            self.db.client.table("users").update({"password": pass_reset}).eq("username", target_user).execute()
            print(f"[BERHASIL] Password untuk '{target_user}' berhasil di-reset menjadi '{pass_reset}'.")
        except Exception as e:
            print(f"[ERROR] Gagal melakukan reset password: {e}")

    def tampilkan_menu(self):
        while True:
            print(f"\n=== MENU ADMIN ({self.nama}) ===")
            print("1. Kelola Data Mahasiswa")
            print("2. Kelola Data Dosen")
            print("3. Kelola Mata Kuliah")
            print("4. Kelola Kelas Perkuliahan")
            print("5. Kelola Jadwal Perkuliahan")
            print("6. Lihat Data KRS Mahasiswa")
            print("7. Laporan Akademik")
            print("8. Reset Password Pengguna")
            print("9. Ubah Password Saya")
            print("0. Logout")

            pilihan = input("Pilih menu: ").strip()
            if pilihan == "0":
                self.logout()
                break
            elif pilihan == "1":
                self.kelola_mahasiswa()
            elif pilihan == "2":
                self.kelola_dosen()
            elif pilihan == "3":
                self.mk_service.menu()
            elif pilihan == "8":
                self.reset_password_pengguna()
            elif pilihan == "9":
                self.ubah_password()
            elif pilihan in ["4", "5", "6", "7"]:
                print("\n[INFO] Menu ini belum tersedia (dalam tahap pengembangan).")
            else:
                print("\n[PERINGATAN] Pilihan tidak valid! Masukkan angka 0 sampai 9.")