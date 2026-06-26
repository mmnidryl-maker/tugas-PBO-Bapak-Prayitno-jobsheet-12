import pandas as pd
import folium
import datetime
from abc import ABC, abstractmethod

# 1. DEFINISI KELAS OOP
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

class TempatWisata(Lokasi):
    def __init__(self, nama: str, latitude: float, longitude: float, jenis: str, deskripsi: str):
        super().__init__(nama, latitude, longitude)
        self.jenis_wisata = str(jenis) if jenis else "Umum"
        self.deskripsi = str(deskripsi) if deskripsi else "Tidak ada deskripsi."

    def get_info_popup(self) -> str:
        return f"<h4><b>{self.nama}</b></h4><i>Wisata {self.jenis_wisata}</i><br><br>{self.deskripsi}<br><br>Koordinat: ({self.latitude:.4f}, {self.longitude:.4f})"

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


# TUGAS A: KELAS BARU UNTUK LOKASI BARU
class FasilitasUmum(Lokasi):
    def __init__(self, nama: str, latitude: float, longitude: float, kategori: str, deskripsi: str):
        super().__init__(nama, latitude, longitude)
        self.kategori = str(kategori) if kategori else "Fasilitas Umum"
        self.deskripsi = str(deskripsi) if deskripsi else "Tidak ada deskripsi."

    def get_info_popup(self) -> str:
        return f"<h4><b>{self.nama}</b></h4><i>{self.kategori}</i><br><br>{self.deskripsi}<br><br>Koordinat: ({self.latitude:.4f}, {self.longitude:.4f})"

# 2. FUNGSI BACA DATA & BUAT OBJEK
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
        deskripsi = row.get('Deskripsi', "")
        
        objek = None
        if nama is None or lat is None or lon is None:
            continue
            
        try:
            if 'Wisata' in tipe or tipe == 'Landmark':
                objek = TempatWisata(nama, lat, lon, tipe, deskripsi)
            elif tipe == 'Kuliner':
                objek = Kuliner(nama, lat, lon, deskripsi)
            elif 'Ibadah' in tipe:
                objek = TempatIbadah(nama, lat, lon, "Umum", deskripsi)
            #  TUGAS A: MENGENALI TIPE BARU 
            elif tipe in ['Kantor Pemerintahan', 'Museum', 'Taman Kota']:
                objek = FasilitasUmum(nama, lat, lon, tipe, deskripsi)
                
            if objek:
                list_objek_lokasi.append(objek)
        except Exception as e:
            print(f" -> GAGAL membuat objek untuk '{nama}': {e}")
            
    return list_objek_lokasi


# 3. FUNGSI LOGGING & PEMBUATAN PETA
def tulis_log(pesan: str, file_log: str = "proses_peta.log"):
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
        with open(file_log, 'a', encoding='utf-8') as f:
            f.write(f"[{timestamp}] {pesan}\n")
    except IOError as e:
        print(f"ERROR: Gagal menulis log: {e}")

def buat_peta_lokasi_folium(list_objek: list, file_output: str = "peta_tugas.html"):
    nama_fungsi = "buat_peta_lokasi_folium"
    if not list_objek:
        tulis_log(f"[{nama_fungsi}] Gagal: Tidak ada data lokasi.")
        return

    print(f"\nMemulai pembuatan peta Folium dari {len(list_objek)} lokasi...")
    
    # TUGAS C: BACA KONFIGURASI PETA DARI FILE 
    lat_tengah, lon_tengah, zoom_awal = -6.9929, 110.4200, 13 # Default
    try:
        with open('config_peta.txt', 'r') as f:
            lines = f.readlines()
            lat_tengah = float(lines[0].strip())
            lon_tengah = float(lines[1].strip())
            zoom_awal = int(lines[2].strip())
        print(f" -> Berhasil memuat konfigurasi: ({lat_tengah}, {lon_tengah}), Zoom: {zoom_awal}")
    except (FileNotFoundError, ValueError, IndexError) as e:
        print(f" -> Gagal membaca config_peta.txt (Error: {type(e).__name__}). Menggunakan default Semarang.")
        tulis_log(f"[{nama_fungsi}] Warning: Gagal baca config_peta.txt. Pakai default.")

    # Inisialisasi Peta
    peta = folium.Map(location=[lat_tengah, lon_tengah], zoom_start=zoom_awal)

    jumlah_marker = 0
    for lok in list_objek:
        koordinat = lok.get_koordinat()
        if koordinat != (0.0, 0.0):
            info_popup = lok.get_info_popup()
            
            # TUGAS B: KUSTOMISASI MARKER BERDASARKAN ISINSTANCE 
            if isinstance(lok, TempatWisata):
                warna = 'blue'
                ikon = 'camera' # Icon foto/wisata
            elif isinstance(lok, Kuliner):
                warna = 'red'
                ikon = 'cutlery' # Icon pisau garpu
            elif isinstance(lok, TempatIbadah):
                warna = 'green'
                ikon = 'star'
            elif isinstance(lok, FasilitasUmum):
                warna = 'gray'
                ikon = 'info-sign' # Icon info/fasilitas
            else:
                warna = 'black'
                ikon = 'info-sign'

            folium.Marker(
                location=koordinat, 
                popup=folium.Popup(info_popup, max_width=300),
                tooltip=lok.nama,
                icon=folium.Icon(color=warna, icon=ikon)
            ).add_to(peta)
            jumlah_marker += 1

    # Simpan Peta & Log
    try:
        peta.save(file_output)
        print(f" -> Peta berhasil disimpan sebagai '{file_output}'.")
        tulis_log(f"[{nama_fungsi}] Sukses membuat peta '{file_output}' dengan {jumlah_marker} marker.")
    except Exception as e:
        print(f" -> ERROR menyimpan peta: {e}")
        tulis_log(f"[{nama_fungsi}] ERROR menyimpan peta: {e}")


# KODE UTAMA (TUGAS D)
if __name__ == "__main__":
    NAMA_FILE_CSV = "lokasi_semarang.csv"
    NAMA_FILE_PETA = "peta_tugas_semarang.html"
    
    print("=== Memulai Eksekusi Penugasan Jobsheet 12 ===")
    
    # 1. Baca Data
    df_lokasi = baca_data_lokasi(NAMA_FILE_CSV)
    
    # 2. Buat Objek (Termasuk objek dari kelas baru FasilitasUmum)
    semua_lokasi = buat_objek_lokasi_dari_df(df_lokasi)
    
    # 3. Buat Peta (Menggunakan Config File & Custom Marker)
    buat_peta_lokasi_folium(semua_lokasi, NAMA_FILE_PETA)
    
    print("\n=== Proses Selesai. Silakan buka file HTML untuk melihat hasilnya. ===")