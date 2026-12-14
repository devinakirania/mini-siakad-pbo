from services.database import Database
from models.admin import Admin
from models.dosen import Dosen
from models.mahasiswa import Mahasiswa

class SIAKAD:
    def __init__(self):
        self.db = Database()

    def login(self):
        print("=== LOGIN SIAKAD ===")
        username = input("Username: ").strip()
        password = input("Password: ").strip()

        try:
            pengguna_data = (
                self.db.client.table("users")
                .select("*")
                .eq("username", username)
                .eq("password", password)
                .execute()
            )

            data = pengguna_data.data
            if not data:
                print("\n[PERINGATAN] Username atau password salah!")
                return None

            user = data[0]
            role = user["role"]
            if role == "admin":
                return Admin(user["username"], user["password"], user["nama"], role, self.db)
            elif role == "dosen":
                return Dosen(user["username"], user["password"], user["nama"], role, self.db)
            elif role == "mahasiswa":
                return Mahasiswa(user["username"], user["password"], user["nama"], role, self.db)
            else:
                print("[ERROR] Peran pengguna tidak dikenali.")
                return None
        except Exception as e:
            print(f"[ERROR KONEKSI] Terjadi kesalahan saat menghubungkan ke database: {e}")
            return None

    def jalankan(self):
        while True:
            print("\n====================================")
            print("   SISTEM INFORMASI AKADEMIK (SIAKAD) ")
            print("====================================")
            print("1. Login")
            print("0. Keluar Aplikasi")
            pilihan = input("Pilih menu: ").strip()

            if pilihan == "1":
                pengguna = self.login()
                if pengguna:
                    pengguna.tampilkan_menu()
            elif pilihan == "0":
                print("\nAnda telah keluar dari aplikasi SIAKAD.")
                break
            else:
                print("\n[PERINGATAN] Pilihan tidak valid! Masukkan angka 0 atau 1.")