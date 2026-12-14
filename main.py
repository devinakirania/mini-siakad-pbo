from services.siakad import SIAKAD

if __name__ == "__main__":
    try:
        aplikasi = SIAKAD()
        aplikasi.jalankan()
    except KeyboardInterrupt:
        print("\n\n[INFO] Aplikasi SIAKAD dihentikan oleh pengguna.")
    except Exception as e:
        print(f"\n[ERROR] Terjadi kesalahan: {e}")