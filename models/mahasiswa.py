from models.krs import KRS
from models.pengguna import Pengguna


class Mahasiswa(Pengguna):
    def __init__(self, username: str, password: str, nama: str, role: str, db):
        super().__init__(username, password, nama, role, db)
        self.krs = KRS(self.db)

    def tampilkan_menu(self):
        while True:
            print(f"\n=== MENU MAHASISWA ({self.nama}) ===")
            print("1. Profil Mahasiswa")
            print("2. Lihat Mata Kuliah & Kelas")
            print("3. Pengisian KRS")
            print("4. Lihat KRS Saya")
            print("5. Jadwal Perkuliahan")
            print("6. Lihat Nilai")
            print("7. Transkrip Nilai & IPK")
            print("8. Ubah Password")
            print("0. Logout")

            pilihan = input("Pilih menu: ").strip()
            if pilihan == "0":
                self.logout()
                break
            elif pilihan == "1":
                self.krs.tampilkan_profil(self.username, self.nama)
            elif pilihan == "2":
                kw = input("Cari Kode/Nama MK (kosongkan untuk semua): ").strip()
                hr = input("Filter Hari (kosongkan untuk semua)     : ").strip()
                self.krs.tampilkan_kelas_tersedia(keyword=kw, filter_hari=hr)
            elif pilihan == "3":
                self.krs.isi_krs(self.username)
            elif pilihan == "4":
                self.krs.tampilkan_krs_saya(self.username)
            elif pilihan == "5":
                self.krs.tampilkan_jadwal_kuliah(self.username)
            elif pilihan == "6":
                self.krs.tampilkan_nilai(self.username)
            elif pilihan == "7":
                self.krs.tampilkan_transkrip_dan_ipk(self.username)
            elif pilihan == "8":
                self.ubah_password()
            else:
                print("\n[PERINGATAN] Pilihan tidak valid! Masukkan angka 0 sampai 8.")