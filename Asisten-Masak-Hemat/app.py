import os
from pathlib import Path

import chromadb
import streamlit as st
from dotenv import load_dotenv
from google import genai
from google.genai import types
from sentence_transformers import SentenceTransformer

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DB_DIR = BASE_DIR / "chroma_db"
AMBANG = 0.20
TOP_K = 5

load_dotenv(BASE_DIR / ".env")
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
st.set_page_config(page_title="Asisten Masak Hemat", page_icon="🍳", layout="centered")
st.title("🍳 Asisten Masak Hemat dari Foto Bahan di Kulkas")
st.caption("Rekomendasi resep rumahan berdasarkan bahan yang tersedia dan anggaran.")

api_key = os.getenv("GEMINI_API_KEY", "").strip()
if not api_key or api_key == "isi_api_key_kalian":
    st.error("GEMINI_API_KEY belum diisi. Buat file .env (bukan .env.example), lalu masukkan API key Google AI Studio.")
    st.stop()

@st.cache_resource(show_spinner="Menyiapkan model embedding dan basis resep...")
def siapkan():
    embedder = SentenceTransformer("intfloat/multilingual-e5-small")
    db = chromadb.PersistentClient(path=str(DB_DIR))
    koleksi = db.get_or_create_collection("resep_masakan", metadata={"hnsw:space": "cosine"})
    berkas = sorted(f for f in DATA_DIR.glob("*.txt") if not f.name.startswith("_"))
    if not berkas:
        return genai.Client(api_key=api_key), embedder, koleksi, 0
    dokumen = [f.read_text(encoding="utf-8") for f in berkas]
    vektor = embedder.encode(["passage: " + t for t in dokumen], normalize_embeddings=True)
    koleksi.upsert(ids=[f.stem for f in berkas], documents=dokumen,
                   embeddings=vektor.tolist(), metadatas=[{"file": f.name} for f in berkas])
    return genai.Client(api_key=api_key), embedder, koleksi, len(berkas)

try:
    client, embedder, koleksi, jumlah_resep = siapkan()
except Exception as e:
    st.error(f"Gagal menyiapkan model atau database resep: {e}")
    st.info("Pastikan koneksi internet tersedia saat pertama kali mengunduh model embedding, lalu periksa instalasi requirements.txt.")
    st.stop()

if jumlah_resep == 0 or koleksi.count() == 0:
    st.warning("Belum ada resep di folder data/. Masukkan berkas resep .txt terlebih dahulu.")
    st.stop()

st.success(f"Basis pengetahuan siap: {jumlah_resep} berkas resep dibaca.")
st.subheader("1. Masukkan bahan yang tersedia")
st.write("Unggah foto bahan jika ada. Hasil deteksi bisa dikoreksi sebelum pencarian resep.")
foto = st.file_uploader("Foto bahan makanan (opsional)", type=["jpg", "jpeg", "png"])
if foto is not None:
    st.image(foto, caption="Foto bahan yang diunggah", width=360)
    if st.button("Kenali bahan dari foto", type="secondary"):
        with st.spinner("Gemini sedang mengenali bahan..."):
            try:
                hasil = client.models.generate_content(
                    model=MODEL,
                    contents=[types.Part.from_bytes(data=foto.getvalue(), mime_type=foto.type),
                              "Identifikasi bahan makanan yang tampak jelas pada foto. Jawab hanya daftar nama bahan dalam Bahasa Indonesia, dipisahkan koma. Jangan menebak bahan yang tidak terlihat. Jika tidak ada bahan makanan, jawab TIDAK ADA."])
                st.session_state["bahan_terdeteksi"] = (hasil.text or "").strip()
            except Exception as e:
                st.error(f"Gagal mengenali foto: {e}")

bahan_default = st.session_state.get("bahan_terdeteksi", "")
bahan = st.text_area("Daftar bahan (boleh diedit)", value=bahan_default,
                     placeholder="Contoh: telur, nasi sisa, bawang merah, kecap, cabai")
budget = st.number_input("Budget maksimal (Rp)", min_value=0, value=15000, step=1000,
                          help="Isi 0 jika tidak ingin membatasi anggaran.")
porsi = st.selectbox("Jumlah porsi", [1, 2, 3, 4, 5, 6], index=1)
preferensi = st.selectbox("Preferensi menu", ["Semua menu", "Tanpa daging", "Utamakan bahan sisa", "Menu berkuah", "Menu praktis (maks. 20 menit)"])

if st.button("🔎 Cari rekomendasi resep", type="primary", use_container_width=True):
    if not bahan.strip():
        st.warning("Isi daftar bahan atau unggah foto terlebih dahulu.")
    elif bahan.strip().upper() == "TIDAK ADA":
        st.warning("Tidak ada bahan makanan yang terdeteksi. Coba unggah foto lain atau isi bahan secara manual.")
    else:
        with st.spinner("Mencari resep yang paling sesuai..."):
            try:
                q = embedder.encode("query: resep masakan dengan bahan " + bahan,
                                    normalize_embeddings=True)
                hasil_cari = koleksi.query(query_embeddings=[q.tolist()],
                                           n_results=min(TOP_K, koleksi.count()))
                pasangan = []
                for doc, rid, distance, metadata in zip(
                    hasil_cari["documents"][0], hasil_cari["ids"][0],
                    hasil_cari["distances"][0], hasil_cari["metadatas"][0]):
                    skor = 1 - float(distance)
                    if skor >= AMBANG:
                        pasangan.append((doc, rid, skor, metadata or {}))
                if not pasangan:
                    st.info("Belum ditemukan resep yang cukup relevan. Coba tambahkan bahan lain atau gunakan istilah yang lebih umum.")
                else:
                    konteks = "\n\n".join(
                        f"SUMBER: {meta.get('file', rid)}\nSKOR KEMIRIPAN: {skor:.3f}\n{doc}"
                        for doc, rid, skor, meta in pasangan)
                    prompt = f"""Anda adalah asisten memasak hemat untuk masakan rumahan Indonesia, terutama bahan yang umum tersedia di rumah.
Gunakan HANYA informasi resep dan estimasi yang ada pada KONTEKS. Jangan menciptakan resep, takaran, harga, atau angka gizi baru.
Pilih resep paling sesuai dengan bahan pengguna, budget, porsi, dan preferensi. Bila budget 0, abaikan batas biaya. Bila biaya resep dalam konteks melebihi budget, jangan menyatakan resep itu sesuai budget. Jelaskan bahan yang tersedia, bahan yang kurang, estimasi biaya, estimasi gizi per porsi dari sumber, serta langkah memasak. Jika perlu mengubah jumlah porsi, beri tahu bahwa estimasi biaya/gizi sumber adalah perkiraan dan tidak otomatis akurat untuk porsi baru. Jangan membuat klaim kesehatan atau diet medis.
Jawab dalam Bahasa Indonesia yang jelas dengan susunan: Rekomendasi utama, alasan kecocokan, bahan tersedia, bahan tambahan, langkah memasak, estimasi biaya, estimasi gizi, dan sumber resep. Jika tidak ada yang cocok dengan budget/preferensi, katakan terus terang dan tawarkan resep terdekat tanpa mengklaim sesuai budget.

BAHAN PENGGUNA: {bahan}
BUDGET MAKSIMAL: {('Tidak dibatasi' if budget == 0 else f'Rp{budget:,.0f}')}
JUMLAH PORSI DIMINTA: {porsi}
PREFERENSI: {preferensi}

KONTEKS RESEP HASIL RETRIEVAL:
{konteks}"""
                    jawaban = client.models.generate_content(
                        model=MODEL, contents=prompt,
                        config=types.GenerateContentConfig(temperature=0.2))
                    st.subheader("2. Rekomendasi dari AI")
                    st.markdown(jawaban.text or "Model tidak mengembalikan jawaban. Coba lagi.")
                    with st.expander("Lihat resep yang ditemukan RAG"):
                        for doc, rid, skor, meta in pasangan:
                            st.markdown(f"**{meta.get('file', rid)}** · skor kemiripan {skor:.3f}")
                            st.text(doc)
            except Exception as e:
                st.error(f"Pencarian atau generasi jawaban gagal: {e}")

with st.expander("Tentang sistem dan batasan"):
    st.markdown("""- **Vision AI:** Gemini membaca foto dan mengusulkan nama bahan; pengguna dapat mengoreksi hasilnya.
- **RAG:** teks resep di folder `data/` diubah menjadi embedding multilingual-e5-small dan disimpan di ChromaDB.
- **LLM:** Gemini menyusun jawaban dengan konteks resep hasil retrieval.
- **Estimasi biaya dan gizi:** angka dalam dataset merupakan perkiraan, dapat berubah menurut harga daerah, merek, ukuran bahan, dan cara memasak.
- **Batasan:** hasil deteksi foto dan rekomendasi AI perlu diperiksa pengguna. Aplikasi bukan alat diagnosis atau saran gizi medis.""")
