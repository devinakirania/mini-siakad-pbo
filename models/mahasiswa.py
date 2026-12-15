from models.pengguna import Pengguna

class Mahasiswa(Pengguna):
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
            elif pilihan == "8":
                self.ubah_password() 
            elif pilihan in ["1", "2", "3", "4", "5", "6", "7"]:
                print("\n[INFO] Menu ini belum tersedia (dalam tahap pengembangan).")
            else:
                print("\n[PERINGATAN] Pilihan tidak valid! Masukkan angka 0 sampai 8.")