from models.pengguna import Pengguna
from models.matakuliah import MataKuliah
from models.kelaskuliah import KelasKuliah
from models.matakuliah import PILIHAN_PRODI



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
        prodi = self._pilih_prodi_mahasiswa(wajib=True)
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
            prodi_lama = mhs_lama.get("prodi", "")
            print(
                f"Saat ini -> Nama: {mhs_lama.get('nama')} | Prodi: {prodi_lama} "
                f"| Angkatan: {mhs_lama.get('angkatan')}"
            )
            nama_baru = input("Nama baru (kosongkan jika tetap)    : ").strip()
            prodi_baru = self._pilih_prodi_mahasiswa(wajib=False, default_prodi=prodi_lama)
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

    def _pilih_prodi_mahasiswa(self, wajib: bool = True, default_prodi: str | None = None) -> str | None:
        while True:
            print("\nPilih Prodi Mahasiswa:")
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
        prodi = input("Program Studi : ").strip().title()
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
            prodi_baru = input("Prodi baru (kosongkan jika tetap): ").strip().title()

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
            elif pilihan == "4":
                self.kelola_kelas()
            elif pilihan == "5":
                self.kelola_jadwal()
            elif pilihan == "6":
                self.lihat_krs_mahasiswa()
            elif pilihan == "7":
                self.laporan_akademik()
            elif pilihan == "8":
                self.reset_password_pengguna()
            elif pilihan == "9":
                self.ubah_password()
            else:
                print("\n[PERINGATAN] Pilihan tidak valid! Masukkan angka 0 sampai 9.")

        # --- MENU 4: KELOLA KELAS PERKULIAHAN ---
    def _buat_objek_kelas(self, row):
        return KelasKuliah(
            row["id_kelas"], row["kode_mk"], row["nidn_dosen"],
            row["nama_kelas"], row["kapasitas"],
            row.get("hari"), row.get("jam"), row.get("ruangan"),
        )

    def _ambil_daftar_kelas(self):
        data = self.db.client.table("kelas_kuliah").select("*").order("id_kelas").execute().data or []
        return [self._buat_objek_kelas(row) for row in data]

    def _tampilkan_kelas(self):
        try:
            daftar_kelas = self._ambil_daftar_kelas()
            if not daftar_kelas:
                print("\n[INFO] Belum ada data kelas kuliah.")
                return []
            print("\n=== DATA KELAS PERKULIAHAN ===")
            print(f"{'ID':<5} | {'Kode MK':<10} | {'Nama Kelas':<15} | {'NIDN Dosen':<15} | {'Kapasitas':<9}")
            print("-" * 66)
            for kelas in daftar_kelas:
                print(
                    f"{str(kelas.id_kelas):<5} | {str(kelas.kode_mk):<10} | "
                    f"{str(kelas.nama_kelas):<15} | {str(kelas.get_nidn_dosen()):<15} | "
                    f"{str(kelas.get_kapasitas()):<9}"
                )
            return daftar_kelas
        except Exception as e:
            print(f"[ERROR] Gagal menampilkan kelas: {e}")
            return []

    def _tambah_kelas(self):
        print("\n=== TAMBAH KELAS PERKULIAHAN ===")
        try:
            mk = self.db.client.table("matakuliah").select("*").execute().data or []
            dosen = self.db.client.table("dosen").select("nidn, nama").execute().data or []
            if not mk or not dosen:
                print("[GAGAL] Data mata kuliah atau dosen masih kosong.")
                return

            print("\nDaftar Mata Kuliah:")
            for m in mk:
                print(f"  {m.get('kode_mk')} - {m.get('nama_mk', m.get('nama', ''))}")
            kode_mk = input("\nKode MK : ").strip()
            if not any(m.get("kode_mk") == kode_mk for m in mk):
                print("[GAGAL] Kode MK tidak ditemukan.")
                return

            print("\nDaftar Dosen:")
            for d in dosen:
                print(f"  {d.get('nidn')} - {d.get('nama')}")
            nidn = input("\nNIDN Dosen : ").strip()
            if not any(d.get("nidn") == nidn for d in dosen):
                print("[GAGAL] NIDN tidak ditemukan.")
                return

            nama_kelas = input("Nama Kelas (contoh TIF RP 25F) : ").strip()
            if not nama_kelas:
                print("[GAGAL] Nama kelas wajib diisi!")
                return

            kapasitas_raw = input("Kapasitas : ").strip()
            if not kapasitas_raw.isdigit():
                print("[GAGAL] Kapasitas harus berupa angka!")
                return
            kapasitas = int(kapasitas_raw)

            kelas = KelasKuliah(None, kode_mk, nidn, nama_kelas, 1)
            kelas.set_kapasitas(kapasitas)
            self.db.client.table("kelas_kuliah").insert(kelas.to_dict()).execute()
            print("[BERHASIL] Kelas ditambahkan.")
        except ValueError as e:
            print(f"[GAGAL] Input tidak valid: {e}")
        except Exception as e:
            print(f"[ERROR] Gagal menambah kelas: {e}")

    def _ubah_kelas(self):
        print("\n=== UBAH DATA KELAS ===")
        daftar_kelas = self._tampilkan_kelas()
        if not daftar_kelas:
            return

        id_pilih = input("\nMasukkan ID kelas yang akan diubah: ").strip()
        pilihan = [k for k in daftar_kelas if str(k.id_kelas) == id_pilih]
        if not pilihan:
            print("[GAGAL] ID kelas tidak ditemukan.")
            return

        kelas = pilihan[0]
        try:
            print(
                f"Saat ini -> Dosen: {kelas.get_nidn_dosen()} | Nama Kelas: {kelas.nama_kelas} "
                f"| Kapasitas: {kelas.get_kapasitas()}"
            )
            nidn_baru = input("NIDN dosen baru (kosongkan jika tetap)  : ").strip()
            nama_baru = input("Nama kelas baru (kosongkan jika tetap)  : ").strip()
            kapasitas_baru_raw = input("Kapasitas baru (kosongkan jika tetap)   : ").strip()

            if not nidn_baru and not nama_baru and not kapasitas_baru_raw:
                print("[INFO] Tidak ada perubahan data.")
                return

            if nidn_baru:
                ada = self.db.client.table("dosen").select("nidn").eq("nidn", nidn_baru).execute().data
                if not ada:
                    print("[GAGAL] NIDN tidak ditemukan.")
                    return
                kelas.set_nidn_dosen(nidn_baru)
            if nama_baru:
                kelas.nama_kelas = nama_baru
            if kapasitas_baru_raw:
                if not kapasitas_baru_raw.isdigit():
                    print("[GAGAL] Kapasitas harus berupa angka!")
                    return
                kelas.set_kapasitas(int(kapasitas_baru_raw))

            self.db.client.table("kelas_kuliah").update({
                "nidn_dosen": kelas.get_nidn_dosen(),
                "nama_kelas": kelas.nama_kelas,
                "kapasitas": kelas.get_kapasitas(),
            }).eq("id_kelas", kelas.id_kelas).execute()
            print(f"[BERHASIL] Kelas ID '{kelas.id_kelas}' diperbarui.")
        except ValueError as e:
            print(f"[GAGAL] Input tidak valid: {e}")
        except Exception as e:
            print(f"[ERROR] Gagal mengubah kelas: {e}")

    def _hapus_kelas(self):
        print("\n=== HAPUS DATA KELAS ===")
        daftar_kelas = self._tampilkan_kelas()
        if not daftar_kelas:
            return

        id_pilih = input("\nMasukkan ID kelas yang akan dihapus: ").strip()
        pilihan = [k for k in daftar_kelas if str(k.id_kelas) == id_pilih]
        if not pilihan:
            print("[GAGAL] ID kelas tidak ditemukan.")
            return

        kelas = pilihan[0]
        try:
            konfirmasi = input(
                f"Hapus kelas '{kelas.kode_mk} - {kelas.nama_kelas}'? (y/n): "
            ).strip().lower()
            if konfirmasi != "y":
                print("[INFO] Penghapusan dibatalkan.")
                return

            self.db.client.table("kelas_kuliah").delete().eq("id_kelas", kelas.id_kelas).execute()
            print(f"[BERHASIL] Kelas ID '{kelas.id_kelas}' dihapus.")
        except Exception as e:
            print(f"[ERROR] Gagal menghapus kelas (mungkin sudah dipakai di KRS mahasiswa): {e}")

    def kelola_kelas(self):
        while True:
            print("\n--- KELOLA KELAS PERKULIAHAN ---")
            print("1. Lihat Kelas")
            print("2. Tambah Kelas")
            print("3. Ubah Data Kelas")
            print("4. Hapus Data Kelas")
            print("0. Kembali ke Menu Admin")
            pilih = input("Pilih aksi: ").strip()
            if pilih == "1":
                self._tampilkan_kelas()
            elif pilih == "2":
                self._tambah_kelas()
            elif pilih == "3":
                self._ubah_kelas()
            elif pilih == "4":
                self._hapus_kelas()
            elif pilih == "0":
                break
            else:
                print("[PERINGATAN] Pilihan tidak valid.")

    # --- MENU 5: KELOLA JADWAL PERKULIAHAN ---
    def _tampilkan_jadwal(self):
        try:
            daftar_kelas = self._ambil_daftar_kelas()
            if not daftar_kelas:
                print("\n[INFO] Belum ada kelas kuliah.")
                return []
            print("\n===== JADWAL PERKULIAHAN =====")
            print(f"{'ID':<5} | {'Kode MK':<10} | {'Kelas':<15} | {'Hari':<8} | {'Jam':<13} | {'Ruangan':<10}")
            print("-" * 74)
            for kelas in daftar_kelas:
                print(
                    f"{str(kelas.id_kelas):<5} | {str(kelas.kode_mk):<10} | "
                    f"{str(kelas.nama_kelas):<15} | {str(kelas.hari or '-'):<8} | "
                    f"{str(kelas.jam or '-'):<13} | {str(kelas.ruangan or '-'):<10}"
                )
            return daftar_kelas
        except Exception as e:
            print(f"[ERROR] Gagal menampilkan jadwal: {e}")
            return []

    def _atur_jadwal(self):
        daftar_kelas = self._tampilkan_jadwal()
        if not daftar_kelas:
            return

        id_pilih = input("\nMasukkan ID kelas yang jadwalnya diatur (kosongkan untuk batal): ").strip()
        if not id_pilih:
            return
        pilihan = [k for k in daftar_kelas if str(k.id_kelas) == id_pilih]
        if not pilihan:
            print("[GAGAL] ID kelas tidak ditemukan.")
            return

        kelas = pilihan[0]
        try:
            hari = input("Hari: ").strip().capitalize()
            if hari not in KelasKuliah.HARI_VALID:
                print("[GAGAL] Hari tidak valid! Pilih: " + ", ".join(KelasKuliah.HARI_VALID))
                return
            jam = input("Jam (contoh 08:00-10:00): ").strip()
            KelasKuliah.validasi_jam(jam)
            ruangan = input("Ruangan: ").strip()
            kelas.atur_jadwal(hari, jam, ruangan)

            self.db.client.table("kelas_kuliah").update(
                {"hari": kelas.hari, "jam": kelas.jam, "ruangan": kelas.ruangan}
            ).eq("id_kelas", kelas.id_kelas).execute()
            print("[BERHASIL] Jadwal disimpan.")
        except ValueError as e:
            print(f"[GAGAL] {e}")
        except Exception as e:
            print(f"[ERROR] Gagal mengatur jadwal: {e}")

    def _kosongkan_jadwal(self):
        daftar_kelas = self._tampilkan_jadwal()
        if not daftar_kelas:
            return

        id_pilih = input("\nMasukkan ID kelas yang jadwalnya dikosongkan (kosongkan untuk batal): ").strip()
        if not id_pilih:
            return
        pilihan = [k for k in daftar_kelas if str(k.id_kelas) == id_pilih]
        if not pilihan:
            print("[GAGAL] ID kelas tidak ditemukan.")
            return

        kelas = pilihan[0]
        if not kelas.sudah_ada_jadwal():
            print("[INFO] Kelas ini belum punya jadwal.")
            return

        try:
            konfirmasi = input(
                f"Kosongkan jadwal kelas '{kelas.kode_mk} - {kelas.nama_kelas}'? (y/n): "
            ).strip().lower()
            if konfirmasi != "y":
                print("[INFO] Dibatalkan.")
                return

            kelas.kosongkan_jadwal()
            self.db.client.table("kelas_kuliah").update(
                {"hari": "", "jam": "", "ruangan": ""}
            ).eq("id_kelas", kelas.id_kelas).execute()
            print("[BERHASIL] Jadwal dikosongkan.")
        except Exception as e:
            print(f"[ERROR] Gagal mengosongkan jadwal: {e}")

    def kelola_jadwal(self):
        while True:
            print("\n--- KELOLA JADWAL PERKULIAHAN ---")
            print("1. Lihat Jadwal")
            print("2. Atur Jadwal")
            print("3. Kosongkan Jadwal")
            print("0. Kembali ke Menu Admin")
            pilih = input("Pilih aksi: ").strip()
            if pilih == "1":
                self._tampilkan_jadwal()
            elif pilih == "2":
                self._atur_jadwal()
            elif pilih == "3":
                self._kosongkan_jadwal()
            elif pilih == "0":
                break
            else:
                print("[PERINGATAN] Pilihan tidak valid.")

    # --- MENU 6: LIHAT DATA KRS MAHASISWA ---
    def lihat_krs_mahasiswa(self):
        print("\n=== DATA KRS MAHASISWA PER MATA KULIAH ===")
        try:
            mk = self.db.client.table("matakuliah").select("*").execute().data or []
            if not mk:
                print("[INFO] Belum ada data mata kuliah.")
                return

            print(f"{'Kode MK':<10} | {'Nama Mata Kuliah':<35}")
            print("-" * 48)
            for m in mk:
                print(f"{str(m.get('kode_mk', '')):<10} | {str(m.get('nama_mk', m.get('nama', ''))):<35}")

            kode_mk = input("\nMasukkan kode mata kuliah: ").strip()
            kelas = self.db.client.table("kelas_kuliah").select("*").eq("kode_mk", kode_mk).execute().data or []
            if not kelas:
                print(f"[INFO] Belum ada kelas untuk mata kuliah '{kode_mk}'.")
                return

            nama_kelas = {k["id_kelas"]: k.get("nama_kelas", "") for k in kelas}
            krs = self.db.client.table("krs_nilai").select("*").in_("id_kelas", list(nama_kelas)).execute().data or []
            if not krs:
                print(f"[INFO] Belum ada mahasiswa yang mengambil '{kode_mk}'.")
                return

            nim_list = list({r["nim"] for r in krs})
            mhs = self.db.client.table("mahasiswa").select("nim, nama").in_("nim", nim_list).execute().data or []
            nama_by_nim = {m["nim"]: m["nama"] for m in mhs}

            print(f"\n=== MAHASISWA YANG MENGAMBIL {kode_mk} ===")
            print(f"{'No':<4} | {'NIM':<15} | {'Nama Mahasiswa':<25} | {'Kelas':<15}")
            print("-" * 68)
            for idx, r in enumerate(krs, start=1):
                print(
                    f"{idx:<4} | {str(r['nim']):<15} | "
                    f"{str(nama_by_nim.get(r['nim'], '-')):<25} | "
                    f"{str(nama_kelas.get(r['id_kelas'], '-')):<15}"
                )
        except Exception as e:
            print(f"[ERROR] Gagal menampilkan data KRS: {e}")

   
    # --- MENU 7: LAPORAN AKADEMIK ---
    def laporan_akademik(self):
        print("\n=== LAPORAN AKADEMIK ===")
        try:
            tabel = self.db.client.table
            mahasiswa = tabel("mahasiswa").select("nim").execute().data or []
            kelas = tabel("kelas_kuliah").select("id_kelas").execute().data or []
            krs = tabel("krs_nilai").select("*").execute().data or []
            sudah_dinilai = [r for r in krs if r.get("nilai_huruf")]

            print("\n=== RINGKASAN DATA AKADEMIK ===")
            print(f"{'Keterangan':<35} | {'Jumlah':>8}")
            print("-" * 49)

            laporan = [
                ("Jumlah Mahasiswa", len(mahasiswa)),
                ("Jumlah Kelas", len(kelas)),
                ("Jumlah KRS", len(krs)),
                ("KRS yang sudah ada nilai", len(sudah_dinilai)),
                ("KRS yang belum ada nilai", len(krs) - len(sudah_dinilai))
            ]

            for keterangan, jumlah in laporan:
                print(f"{keterangan:<35} | {jumlah:>8}")

            print("-" * 49)

            print("\n=== REKAP NILAI HURUF ===")
            print(f"{'Nilai Huruf':<35} | {'Jumlah':>8}")
            print("-" * 49)

            for huruf in ["A", "B", "C", "D", "E"]:
                jumlah = len([
                    r for r in sudah_dinilai
                    if str(r["nilai_huruf"]).upper() == huruf
                ])
                print(f"{'Nilai ' + huruf:<35} | {jumlah:>8}")

            print("-" * 49)

        except Exception as e:
            print(f"[ERROR] Gagal membuat laporan: {e}")
