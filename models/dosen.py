from models.pengguna import Pengguna

class Dosen(Pengguna):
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
            elif pilihan == "7":
                self.ubah_password()  # Memanggil fungsi dari class induk Pengguna
            elif pilihan in ["1", "2", "3", "4", "5", "6"]:
                print("\n[INFO] Menu ini belum tersedia (dalam tahap pengembangan).")
            else:
                print("\n[PERINGATAN] Pilihan tidak valid! Masukkan angka 0 sampai 7.")