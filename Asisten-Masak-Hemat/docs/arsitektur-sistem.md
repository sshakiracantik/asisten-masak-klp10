ARSITEKTUR SISTEM ASISTEN MASAK HEMAT
1. Gambaran Umum

Asisten Masak Hemat merupakan aplikasi rekomendasi resep makanan berbasis Artificial Intelligence dengan pendekatan Retrieval-Augmented Generation (RAG) dan pemrosesan gambar.

2. Komponen Sistem
Pengguna: memasukkan foto bahan makanan dan anggaran.
Streamlit: menyediakan antarmuka aplikasi.
Model Vision: memproses gambar dan mengidentifikasi bahan makanan.
ChromaDB: menyimpan dan mengambil data resep melalui pencarian berbasis vektor.
Large Language Model: membantu menghasilkan rekomendasi dan instruksi memasak.
3. Alur Sistem
Pengguna memasukkan foto bahan makanan.
Sistem memproses gambar menggunakan model vision.
Bahan makanan yang teridentifikasi digunakan sebagai informasi pencarian.
Sistem mengambil resep relevan dari database.
Model AI menyusun rekomendasi resep berdasarkan hasil pencarian dan anggaran.
Hasil ditampilkan melalui Streamlit.
4. Teknologi

Python, Streamlit, Google Gemini AI, ChromaDB, dan Sentence Transformers.

5. Tujuan

Menghasilkan rekomendasi resep sederhana, hemat, dan sesuai bahan makanan yang tersedia.