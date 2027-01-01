# Skenario Pengujian Black-Box

Isi kolom hasil aktual dan latensi setelah benar-benar menjalankan aplikasi. Jangan mengklaim lulus sebelum diuji.

| ID | Input / Skenario | Hasil yang diharapkan |
|---|---|---|
| T01 | Foto jelas berisi telur dan tomat | Sistem menampilkan kandidat bahan dan dapat dikoreksi |
| T02 | Foto buram | Sistem memberi hasil atau pesan kegagalan yang wajar |
| T03 | Bahan diketik: nasi, telur, bawang | Resep nasi goreng atau telur relevan muncul |
| T04 | Bahan diketik kosong | Sistem meminta pengguna mengisi bahan |
| T05 | Budget Rp5.000 | Sistem tidak mengklaim resep di atas budget sebagai sesuai |
| T06 | Budget Rp0 | Batas biaya dinonaktifkan |
| T07 | Preferensi tanpa daging | Rekomendasi tidak menggunakan daging |
| T08 | Preferensi menu berkuah | Sistem mengutamakan sup/bubur/sayur bening |
| T09 | Bahan tidak ada di dataset | Sistem menyatakan tidak menemukan kecocokan |
| T10 | Foto bukan makanan | Sistem memberi pesan tidak ada bahan terdeteksi |
| T11 | API key kosong/salah | Sistem menampilkan pesan konfigurasi/API error |
| T12 | Database resep tersedia | Jumlah resep terbaca dan aplikasi dapat dipakai |
| T13 | Jumlah porsi diubah | Jawaban menyebut estimasi sumber tidak otomatis akurat untuk porsi baru |
| T14 | Foto + koreksi bahan manual | Pencarian memakai daftar bahan yang telah dikoreksi |
| T15 | Koneksi internet terputus | Aplikasi menampilkan kegagalan layanan/model dengan pesan yang jelas |
