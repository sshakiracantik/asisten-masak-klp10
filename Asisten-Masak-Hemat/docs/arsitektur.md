# Arsitektur Sistem

```mermaid
flowchart TD
    A[Pengguna] --> B[Streamlit UI]
    B --> C{Input foto?}
    C -->|Ya| D[Gemini Vision: deteksi bahan]
    C -->|Tidak| E[Input bahan manual]
    D --> F[Koreksi daftar bahan]
    E --> F
    F --> G[Embedding multilingual-e5-small]
    G --> H[ChromaDB: retrieval resep]
    H --> I[Dokumen resep terpilih + budget + preferensi]
    I --> J[Gemini LLM: susun rekomendasi]
    J --> K[Resep, langkah, estimasi biaya dan gizi]
```

## Komponen
1. Streamlit menerima foto, daftar bahan, budget, jumlah porsi, dan preferensi.
2. Gemini Vision mengubah foto menjadi daftar kandidat bahan. Pengguna dapat mengoreksi hasilnya.
3. multilingual-e5-small mengubah query dan dokumen resep menjadi embedding.
4. ChromaDB menyimpan embedding dan dokumen resep, lalu mengambil resep paling relevan.
5. Gemini menyusun jawaban dengan konteks hasil retrieval. Prompt membatasi jawaban pada data resep yang ditemukan.

## Catatan metodologis
Implementasi awal melakukan retrieval pada dokumen resep utuh, bukan chunking panjang, karena setiap resep merupakan satu unit informasi yang pendek dan mandiri. Untuk laporan, jelaskan bahwa satu dokumen resep diperlakukan sebagai satu chunk. Ambang kemiripan awal 0,20 adalah parameter prototipe dan perlu dievaluasi melalui eksperimen.
