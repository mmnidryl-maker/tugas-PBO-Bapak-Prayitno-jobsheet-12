import pandas as pd
import folium
import datetime # Untuk timestamp log
import time # Hanya untuk simulasi di kelas jika diperlukan
from abc import ABC, abstractmethod # Impor ABC dan abstractmethod

# --- Definisi Kelas (Salin dari Praktikum 3/4) ---
# (Definisi Lokasi, TempatWisata, Kuliner, TempatIbadah ada di sini)
class Lokasi(ABC):
    def __init__(self, nama: str, latitude: float, longitude: float):
        self.nama = str(nama) if nama else "Tanpa Nama"
        try:
            self.latitude = float(latitude)
            self.longitude = float(longitude)
        except ValueError:
            self.latitude = 0.0
            self.longitude = 0.0
            
    def get_koordinat(self) -> tuple: 
        return (self.latitude, self.longitude)
        
    @abstractmethod
    def get_info_popup(self) -> str: 
        pass
        
    def __repr__(self) -> str: 
        return f"{type(self).__name__}(nama='{self.nama}', lat={self.latitude:.4f}, lon={self.longitude:.4f})"
        
    def __str__(self) -> str: 
        return f"{self.nama} [{type(self).__name__}]"

class TempatWisata(Lokasi):
    def __init__(self, nama: str, latitude: float, longitude: float, jenis: str, deskripsi: str):
        super().__init__(nama, latitude, longitude)
        self.jenis_wisata = str(jenis) if jenis else "Umum"
        self.deskripsi = str(deskripsi) if deskripsi else "Tidak ada deskripsi."
        
    def get_info_popup(self) -> str: 
        return f"<h4><b>{self.nama}</b></h4><i>{self.jenis_wisata}</i><br><br>{self.deskripsi}<br><br>Koordinat: ({self.latitude:.4f}, {self.longitude:.4f})"

class Kuliner(Lokasi):
    def __init__(self, nama: str, latitude: float, longitude: float, menu_andalan: str):
        super().__init__(nama, latitude, longitude)
        self.menu_andalan = str(menu_andalan) if menu_andalan else "Tidak diketahui"
        
    def get_info_popup(self) -> str: 
        return f"<h4><b>{self.nama}</b></h4><i>Kuliner</i><br><br>Menu Andalan: {self.menu_andalan}<br><br>Koordinat: ({self.latitude:.4f}, {self.longitude:.4f})"

class TempatIbadah(Lokasi):
    def __init__(self, nama: str, latitude: float, longitude: float, agama: str = "Umum", deskripsi: str = ""):
        super().__init__(nama, latitude, longitude)
        self.agama = str(agama) if agama else "Umum"
        self.deskripsi = str(deskripsi) if deskripsi else "Tempat Ibadah"
        
    def get_info_popup(self) -> str: 
        return f"<h4><b>{self.nama}</b></h4><i>Tempat Ibadah ({self.agama})</i><br><br>{self.deskripsi}<br><br>Koordinat: ({self.latitude:.4f}, {self.longitude:.4f})"

# --- Fungsi baca data dan buat objek (Salin dari Praktikum 4) ---
def baca_data_lokasi(nama_file: str) -> pd.DataFrame | None:
    try: 
        dataframe = pd.read_csv(nama_file)
        return dataframe
    except FileNotFoundError: 
        print(f"ERROR: File '{nama_file}' tidak ditemukan!")
        return None
    except Exception as e: 
        print(f"ERROR saat membaca file CSV: {type(e).__name__} - {e}")
        return None

def buat_objek_lokasi_dari_df(dataframe: pd.DataFrame) -> list:
    list_objek_lokasi = []
    if dataframe is None or dataframe.empty: 
        return list_objek_lokasi
        
    for index, row in dataframe.iterrows():
        nama = row.get('Nama', None)
        lat = row.get('Latitude', None)
        lon = row.get('Longitude', None)
        tipe = row.get('Tipe', 'Lainnya')
        deskripsi = row.get('Deskripsi', '')
        
        objek = None
        if nama is None or lat is None or lon is None: 
            continue
            
        try:
            if 'Wisata' in tipe or tipe == 'Landmark':
                objek = TempatWisata(nama, lat, lon, tipe, deskripsi)
            elif tipe == 'Kuliner': 
                objek = Kuliner(nama, lat, lon, deskripsi)
            elif 'Ibadah' in tipe: 
                agama_info = "Umum"
                objek = TempatIbadah(nama, lat, lon, agama_info, deskripsi)
                
            if objek: 
                list_objek_lokasi.append(objek)
        except Exception as e: 
            print(f" -> GAGAL membuat objek untuk '{nama}' di baris {index}: {e}")
            
    return list_objek_lokasi

# --- Fungsi untuk Menulis Log ---
def tulis_log(pesan: str, file_log: str = "proses_peta.log"):
    """Menulis pesan log ke file dengan timestamp, menggunakan mode append."""
    timestamp = datetime