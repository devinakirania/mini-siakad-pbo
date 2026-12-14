from models.pengguna import Pengguna

class Admin(Pengguna):
  def reset_password_pengguna(self):
      print("\n=== RESET PASSWORD PENGGUNA ===")
      target_user = input("Masukkan username pengguna yang akan direset passwordnya: ").strip()

      try: 
          cek = self.db.client.table("users").select("username,nama,password").eq("username", target_user).execute().data

          if not cek:
              print(f"[GAGAL] Username '{target_user}' tidak ditemukan di sistem.")
              return

          user_info = cek[0]
          print(f"Ditemukan: {user_info['nama']} (Role: {user_info['role']})")
          pass_reset = input("Masukkan password baru sementara: ").strip()

          if not pass_reset:
                print("[GAGAL] Password baru tidak boleh kosong!")
                return

            # Mengubah password user target di Supabase
          self.db.client.table("users").update({"password": pass_reset}).eq("username", target_user).execute()
          print(f"[BERHASIL] Password untuk '{target_user}' berhasil di-reset menjadi '{pass_reset}'.")
      except Exception as e:
        print(f"[ERROR] Gagal melakukan reset password: {e}")


  def tampilkan_menu(self):
        while True:
            print(f"\n=== MENU ADMIN ({self.nama}) ===")
            print("1. Kelola Data Mahasiswa") #tugas anggota 2
            print("2. Kelola Data Dosen")
            print("3. Kelola Mata Kuliah")
            print("4. Kelola Kelas Perkuliahan")
            print("5. Kelola Jadwal Perkuliahan")
            print("6. Lihat Data KRS Mahasiswa") #tugas anggota 3
            print("7. Laporan Akademik")
            print("8. Reset Password Pengguna")
            print("9. Ubah Password Saya")
            print("0. Logout")
            
            pilihan = input("Pilih menu: ").strip()
            if pilihan == "0":
                self.logout()
                break
            elif pilihan == "8":
                self.reset_password_pengguna()
            elif pilihan == "9":
                self.ubah_password() # Memanggil method milik class induk Pengguna
            elif pilihan in ["1", "2", "3", "4", "5", "6", "7"]:
                print("\n[INFO] Menu ini belum tersedia (dalam tahap pengembangan).")
            else:
                print("\n[PERINGATAN] Pilihan tidak valid! Masukkan angka 0 sampai 9.")