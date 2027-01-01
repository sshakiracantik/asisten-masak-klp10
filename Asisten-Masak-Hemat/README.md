# Asisten Masak Hemat dari Foto Bahan di Kulkas

Aplikasi multimodal sederhana untuk membantu pengguna menemukan resep rumahan dari foto atau daftar bahan yang tersedia, dengan pertimbangan budget dan estimasi gizi.

## Fitur
- Unggah foto bahan (JPG/JPEG/PNG) dan deteksi bahan menggunakan Gemini Vision.
- Koreksi manual daftar bahan sebelum pencarian.
- Retrieval-Augmented Generation (RAG): embedding `intfloat/multilingual-e5-small` dan pencarian semantik pada ChromaDB.
- Gemini menyusun rekomendasi berdasarkan dokumen resep yang ditemukan.
- Input budget, jumlah porsi, dan preferensi menu.
- Dataset awal 15 resep rumahan dengan estimasi biaya dan gizi.

## Persyaratan
- Python 3.10 atau lebih baru (disarankan Python 3.11/3.12 untuk kompatibilitas pustaka).
- Koneksi internet saat pertama kali mengunduh model embedding dan saat memanggil Gemini API.
- API key Google AI Studio.

## Instalasi Windows PowerShell
```powershell
cd "C:\lokasi\Asisten-Masak-Hemat"
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
notepad .env
```
Isi `GEMINI_API_KEY` di `.env`, simpan, lalu jalankan:
```powershell
streamlit run app.py
```
Buka `http://localhost:8501`.

## Struktur
- `app.py`: antarmuka Streamlit, Gemini Vision, retrieval ChromaDB, dan generasi jawaban.
- `data/*.txt`: satu dokumen per resep.
- `chroma_db/`: database lokal yang dibuat otomatis (tidak perlu dimasukkan ke Git).
- `.env`: rahasia API key, jangan unggah ke GitHub.

## Cara menambah resep
Buat satu file `.txt` baru di folder `data/`. Gunakan field: Nama, Porsi, Bahan dan takaran, Langkah memasak, Estimasi biaya, Estimasi gizi, Sumber. Setelah menambah resep, hentikan aplikasi dengan Ctrl+C dan jalankan ulang.

## Catatan ilmiah dan batasan
Dataset awal merupakan data resep kurasi untuk prototipe. Angka biaya dan gizi adalah estimasi edukatif, bukan hasil uji laboratorium atau harga pasar real-time. Cantumkan metode penyusunan dan batasan ini dalam laporan. Sistem vision dapat salah mengenali bahan; pengguna perlu memeriksa dan mengoreksi hasil deteksi. Rekomendasi bukan nasihat medis.

## Evaluasi yang harus dilakukan sebelum laporan final
Uji minimal 10–15 skenario: bahan lengkap, bahan sebagian, bahan di luar dataset, budget rendah, preferensi tertentu, foto jelas, foto buram, dan input tanpa bahan. Catat hasil aktual dan latensi; jangan mengisi angka hasil pengujian sebelum pengujian benar-benar dilakukan.
