from abc import ABC, abstractmethod

class Pengguna(ABC):
    def __init__(self, username: str, password: str, nama: str, role: str, db):
        self.username = username
        self.password = password
        self.nama = nama
        self.role = role
        self.db = db

    def logout(self):
        print(f"\n[INFO] Sampai jumpa, {self.nama}. Anda berhasil logout.")

    def ubah_password(self):
        print("\n=== UBAH PASSWORD ===")
        pass_lama = input("Masukkan password lama : ").strip()
        
        if pass_lama != self.password:
            print("[GAGAL] Password lama tidak sesuai!")
            return

        pass_baru = input("Masukkan password baru : ").strip()
        konfirmasi = input("Ulangi password baru   : ").strip()

        if not pass_baru:
            print("[GAGAL] Password baru tidak boleh kosong!")
            return
        if pass_baru == self.password:
            print("[GAGAL] Password baru tidak boleh sama dengan password lama!")
            return
        if pass_baru != konfirmasi:
            print("[GAGAL] Konfirmasi password baru tidak cocok!")
            return

        try:
            self.db.client.table("users").update({"password": pass_baru}).eq("username", self.username).execute()
            self.password = pass_baru
            print("[BERHASIL] Password Anda telah diperbarui!")
        except Exception as e:
            print(f"[ERROR] Gagal mengubah password: {e}")

    @abstractmethod
    def tampilkan_menu(self):
        pass