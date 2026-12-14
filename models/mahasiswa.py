from models.pengguna import Pengguna

class Mahasiswa(Pengguna):
    def tampilkan_menu(self):
        while True:
            print(f"\n=== MENU MAHASISWA ({self.nama}) ===")
            print("1. Profil Mahasiswa (Tugas Anggota 4)")
            print("2. Lihat Data Mata Kuliah & Kelas (Tugas Anggota 4)")
            print("3. Pengisian KRS(Tugas Anggota 4)")
            print("4. Lihat KRS Saya (Tugas Anggota 4)")
            print("5. Jadwal Perkuliahan (Tugas Anggota 4)")
            print("6. Lihat Nilai (Tugas Anggota 4)")
            print("7. Lihat Transkrip Nilai & IPK (Tugas Anggota 4)")
            print("0. Logout")
            pilihan = input("Pilih menu: ").strip()
            if pilihan == "0":
                self.logout()
                break
            elif pilihan in ["1", "2", "3", "4", "5", "6", "7"]:
                print("\n[INFO] Menu ini belum tersedia (dalam tahap pengembangan).")
            else:
                print("\n[PERINGATAN] Pilihan tidak valid! Masukkan angka 0 sampai 7.")