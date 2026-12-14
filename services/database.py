import os
from dotenv import load_dotenv
from supabase import create_client, Client

class Database:
    def __init__(self):
        load_dotenv()
        url = os.getenv("SUPABASE_URL")
        key = os.getenv("SUPABASE_KEY")
        if not url or not key:
            raise ValueError("SUPABASE_URL atau SUPABASE_KEY belum diisi di file .env")
        self.client: Client = create_client(url, key)

def admin_cari_mahasiswa(self, keyword: str = "", filter_prodi: str = ""):
        query = self.client.table("mahasiswa").select("*")
        if keyword:
            query = query.or_(f"nim.ilike.%{keyword}%,nama.ilike.%{keyword}%")
        if filter_prodi:
            query = query.ilike("prodi", f"%{filter_prodi}%")
        return query.execute().data

def admin_cari_dosen(self, keyword: str = "", filter_prodi: str = ""):
        query = self.client.table("dosen").select("*")
        if keyword:
            query = query.or_(f"nidn.ilike.%{keyword}%,nama.ilike.%{keyword}%")
        if filter_prodi:
            query = query.ilike("prodi", f"%{filter_prodi}%")
        return query.execute().data

def admin_cari_matakuliah(self, keyword: str = ""):
        query = self.client.table("matakuliah").select("*")
        if keyword:
            query = query.or_(f"kode_mk.ilike.%{keyword}%,nama_mk.ilike.%{keyword}%")
        return query.execute().data

def dosen_cari_mahasiswa_kelas(self, nidn_dosen: str, keyword: str = ""):
        response = (
            self.client.table("krs_nilai")
            .select("id_krs, nilai_huruf, mahasiswa(nim, nama, prodi), kelas_kuliah!inner(nama_kelas, nidn_dosen, matakuliah(nama_mk))")
            .eq("kelas_kuliah.nidn_dosen", nidn_dosen)
            .execute()
        )
        
        hasil = response.data
        if keyword:
            kata = keyword.lower()
            hasil = [
                item for item in hasil
                if kata in item["mahasiswa"]["nim"].lower() or kata in item["mahasiswa"]["nama"].lower()
            ]
        return hasil

def mahasiswa_cari_kelas(self, keyword: str = "", filter_hari: str = ""):
        query = self.client.table("kelas_kuliah").select(
            "id_kelas, nama_kelas, kapasitas, hari, jam, ruangan, matakuliah(kode_mk, nama_mk, sks), dosen(nama)"
        )
        
        if filter_hari:
            query = query.ilike("hari", f"%{filter_hari}%")
            
        hasil = query.execute().data
        
        if keyword:
            kata = keyword.lower()
            hasil = [
                item for item in hasil
                if kata in item["matakuliah"]["kode_mk"].lower() or kata in item["matakuliah"]["nama_mk"].lower()
            ]
        return hasil