import re


class KelasKuliah:
    HARI_VALID = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]

    def __init__(self, id_kelas, kode_mk, nidn_dosen, nama_kelas, kapasitas,
                 hari=None, jam=None, ruangan=None):
        self.id_kelas = id_kelas
        self.kode_mk = kode_mk
        self.nama_kelas = nama_kelas
        self.__nidn_dosen = nidn_dosen
        self.__kapasitas = kapasitas
        self.hari = hari
        self.jam = jam
        self.ruangan = ruangan

    def get_nidn_dosen(self):
        return self.__nidn_dosen

    def set_nidn_dosen(self, nidn_dosen):
        if not nidn_dosen:
            raise ValueError("NIDN dosen tidak boleh kosong!")
        self.__nidn_dosen = nidn_dosen

    def get_kapasitas(self):
        return self.__kapasitas

    def set_kapasitas(self, kapasitas):
        if kapasitas <= 0:
            raise ValueError("Kapasitas harus lebih dari 0!")
        self.__kapasitas = kapasitas

    @staticmethod
    def validasi_jam(jam):
        if not re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d-([01]\d|2[0-3]):[0-5]\d", jam):
            raise ValueError("Format jam harus HH:MM-HH:MM, contoh 08:00-10:00!")
        mulai, selesai = jam.split("-")
        if mulai >= selesai:
            raise ValueError("Jam selesai harus lebih besar dari jam mulai!")

    def atur_jadwal(self, hari, jam, ruangan):
        if hari not in self.HARI_VALID:
            raise ValueError("Hari tidak valid! Pilih: " + ", ".join(self.HARI_VALID))
        self.validasi_jam(jam)
        if not ruangan:
            raise ValueError("Ruangan wajib diisi!")
        self.hari = hari
        self.jam = jam
        self.ruangan = ruangan

    def sudah_ada_jadwal(self):
        return bool(self.hari and self.jam and self.ruangan)
    
    def kosongkan_jadwal(self):
        self.hari = None
        self.jam = None
        self.ruangan = None

    def sisa_kapasitas(self, jumlah_terisi):
        return self.__kapasitas - jumlah_terisi

    def tampilkan_info(self):
        print("ID Kelas   :", self.id_kelas)
        print("Kode MK    :", self.kode_mk)
        print("Nama Kelas :", self.nama_kelas)
        print("Dosen      :", self.__nidn_dosen)
        print("Kapasitas  :", self.__kapasitas)

    def tampilkan_jadwal(self):
        if self.sudah_ada_jadwal():
            print(f"{self.kode_mk} kelas {self.nama_kelas}: "
                  f"{self.hari}, {self.jam}, ruang {self.ruangan}")
        else:
            print(f"{self.kode_mk} kelas {self.nama_kelas}: jadwal belum diatur")

    def to_dict(self):
        return {
            "kode_mk": self.kode_mk,
            "nidn_dosen": self.__nidn_dosen,
            "nama_kelas": self.nama_kelas,
            "kapasitas": self.__kapasitas,
            "hari": self.hari or "",
            "jam": self.jam or "",
            "ruangan": self.ruangan or "",
        }