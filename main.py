class siakad:
    def __init__(self):
        self.mahasiswa = []
        self.matakuliah = []
        self.nilai = []

    def tambah_mahasiswa(self, nama, nim):
        self.mahasiswa.append({'nama': nama, 'nim': nim})

    def tambah_matakuliah(self, nama_matkul, kode_matkul):
        self.matakuliah.append({'nama_matkul': nama_matkul, 'kode_matkul': kode_matkul})

    def tambah_nilai(self, nim, kode_matkul, nilai):
        self.nilai.append({'nim': nim, 'kode_matkul': kode_matkul, 'nilai': nilai})

    def tampilkan_mahasiswa(self):
        for mhs in self.mahasiswa:
            print(f"NIM: {mhs['nim']}, Nama: {mhs['nama']}")

    def tampilkan_matakuliah(self):uyh
        for mk in self.matakuliah:
            print(f"Kode Matkul: {mk['kode_matkul']}, Nama Matkul: {mk['nama_matkul']}")

    def tampilkan_nilai(self):
        for n in self.nilai:
            print(f"NIM: {n['nim']}, Kode Matkul: {n['kode_matkul']}, Nilai: {n['nilai']}")