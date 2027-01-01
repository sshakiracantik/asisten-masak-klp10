
import os
from pathlib import Path
from html import escape

import chromadb
import streamlit as st
from dotenv import load_dotenv
from google import genai
from google.genai import types
from sentence_transformers import SentenceTransformer


# =====================================================
# 1. KONFIGURASI APLIKASI
# =====================================================

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DB_DIR = BASE_DIR / "chroma_db"

AMBANG = 0.20
TOP_K = 5

st.set_page_config(
    page_title="Asisten Masak Hemat",
    page_icon="🍃",
    layout="wide",
    initial_sidebar_state="expanded"
)

load_dotenv(BASE_DIR / ".env")

# API KEY: mendukung lokal dan Streamlit Cloud
API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    try:
        API_KEY = st.secrets["GEMINI_API_KEY"]
    except Exception:
        API_KEY = None

MODEL_GEMINI = os.getenv(
    "GEMINI_MODEL",
    "gemini-3.5-flash-lite"
)


# =====================================================
# 2. DESAIN ANTARMUKA
# =====================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Playfair+Display:wght@600;700&display=swap');

:root {
    --cream: #F8F7F0;
    --sage: #718B72;
    --sage-dark: #4E6952;
    --orange: #D9855B;
    --text: #3D453A;
    --muted: #929589;
    --border: #E8E8DE;
}

.stApp {
    background: var(--cream);
    color: var(--text);
    font-family: 'DM Sans', sans-serif;
}

.block-container {
    max-width: 1200px;
    padding: 2rem 2.2rem 3rem;
}

[data-testid="stSidebar"] {
    background: #F0F1E9;
    border-right: 1px solid #E2E6DB;
}

[data-testid="stSidebar"] .block-container {
    padding: 1.4rem 1.1rem;
}

.sidebar-brand {
    padding: 8px 3px 19px;
}

.sidebar-logo {
    width: 58px;
    height: 58px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: linear-gradient(145deg, #E1EBDD, #F5EBDD);
    border: 1px solid #DCE5D7;
    border-radius: 17px;
    margin-bottom: 14px;
}

.sidebar-logo svg {
    width: 43px;
    height: 43px;
}

.sidebar-brand h2 {
    font-family: 'Playfair Display', serif;
    color: #405642;
    font-size: 20px;
    margin: 0;
}

.sidebar-brand p {
    color: #929589;
    font-size: 11px;
    margin-top: 4px;
}

.hero {
    position: relative;
    overflow: hidden;
    border-radius: 23px;
    min-height: 285px;
    padding: 39px;
    margin-bottom: 29px;
    background-image:
        linear-gradient(
            90deg,
            rgba(224, 235, 217, 0.96) 0%,
            rgba(224, 235, 217, 0.90) 48%,
            rgba(224, 235, 217, 0.55) 100%
        ),
        url("https://images.unsplash.com/photo-1547592180-85f173990554?auto=format&fit=crop&w=1600&q=85");
    background-size: cover;
    background-position: center 48%;
    border: 1px solid #DCE6D7;
    box-shadow: 0 5px 18px rgba(64, 86, 66, 0.05);
}

.hero-content {
    max-width: 650px;
    position: relative;
    z-index: 2;
}

.hero-tag {
    display: inline-block;
    background: rgba(255,255,255,0.55);
    color: #58745B;
    padding: 8px 14px;
    border-radius: 30px;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 1.5px;
    margin-bottom: 18px;
    border: 1px solid rgba(255,255,255,0.45);
}

.hero h1 {
    font-family: 'Playfair Display', serif;
    font-size: 40px;
    line-height: 1.2;
    color: #344936;
    margin: 0 0 13px;
}

.hero p {
    font-size: 14px;
    color: #627263;
    max-width: 560px;
    margin: 0;
}

.section-title {
    font-size: 20px;
    font-weight: 800;
    color: #414B3E;
    margin: 22px 0 4px;
}

.section-description {
    font-size: 13px;
    color: var(--muted);
    margin-bottom: 17px;
}

.metric-card {
    background: #FFFFFF;
    border: 1px solid #E9E8DE;
    border-radius: 18px;
    padding: 17px 16px;
    min-height: 120px;
    display: flex;
    align-items: center;
    gap: 15px;
    box-shadow: 0 3px 12px rgba(70, 74, 55, 0.025);
    transition: transform 0.2s ease, box-shadow 0.2s ease;
}

.metric-card:hover {
    transform: translateY(-2px);
    box-shadow: 0 7px 18px rgba(70, 74, 55, 0.07);
}

.metric-art {
    width: 76px;
    height: 76px;
    flex-shrink: 0;
    display: flex;
    align-items: center;
    justify-content: center;
    background: #F2F3E9;
    border-radius: 17px;
    overflow: hidden;
}

.metric-art svg {
    width: 68px;
    height: 68px;
}

.metric-label {
    color: #929589;
    font-size: 11px;
    margin-bottom: 5px;
}

.metric-value {
    color: #405442;
    font-size: 21px;
    font-weight: 800;
    line-height: 1.3;
}

.metric-note {
    color: #AAA99E;
    font-size: 10px;
    margin-top: 5px;
}

.surface {
    background: #FFFFFF;
    border: 1px solid var(--border);
    border-radius: 18px;
    padding: 21px;
    margin-bottom: 15px;
}

.surface-heading {
    color: #405442;
    font-size: 16px;
    font-weight: 800;
    margin-bottom: 4px;
}

.surface-caption {
    font-size: 12px;
    color: var(--muted);
}

.tip-card {
    background: #F5E9DC;
    border: 1px solid #EBDCCB;
    border-radius: 13px;
    padding: 14px;
    color: #A56C4D;
    font-size: 12px;
    line-height: 1.7;
}

.stButton button {
    border-radius: 11px;
    min-height: 43px;
    font-weight: 700;
    transition: 0.2s ease;
}

.stButton button[kind="primary"] {
    background: var(--sage);
    color: white;
    border: 1px solid var(--sage);
}

.stButton button[kind="primary"]:hover {
    background: var(--sage-dark);
    border-color: var(--sage-dark);
}

.stTextArea textarea,
.stNumberInput input,
.stSelectbox div[data-baseweb="select"] {
    border-radius: 10px;
}

div[data-testid="stFileUploader"] {
    background: #FFFCF8;
    border: 1px dashed #C8D4C1;
    border-radius: 14px;
    padding: 12px;
}

div[data-testid="stChatMessage"] {
    background: white;
    border: 1px solid var(--border);
    border-radius: 15px;
    padding: 16px;
    margin-bottom: 12px;
}

div[data-testid="stExpander"] {
    background: white;
    border: 1px solid var(--border);
    border-radius: 13px;
}

.stTabs [data-baseweb="tab-list"] {
    gap: 9px;
    background: transparent;
}

.stTabs [data-baseweb="tab"] {
    border-radius: 10px;
    padding: 10px 16px;
}

.stTabs [aria-selected="true"] {
    color: var(--sage-dark) !important;
}

hr {
    border-color: var(--border);
}

.footer {
    text-align: center;
    color: #A49E91;
    font-size: 11px;
    padding-top: 25px;
    margin-top: 35px;
    border-top: 1px solid var(--border);
}

@media (max-width: 700px) {
    .block-container {
        padding: 1rem;
    }

    .hero {
        padding: 25px 20px;
        min-height: 230px;
    }

    .hero h1 {
        font-size: 29px;
    }

    .metric-card {
        padding: 12px;
        gap: 9px;
    }

    .metric-art {
        width: 55px;
        height: 55px;
    }

    .metric-art svg {
        width: 50px;
        height: 50px;
    }

    .metric-value {
        font-size: 17px;
    }
}
</style>
""", unsafe_allow_html=True)


# =====================================================
# 3. ILUSTRASI SVG
# =====================================================

# Logo topi koki saja, tanpa coretan atau garis silang.

ICON_CHEF = """
<svg viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">
    <path
        d="M23 51
           C14 48 10 39 14 30
           C17 22 25 19 33 22
           C32 11 43 5 53 10
           C62 3 76 10 76 22
           C87 22 94 32 90 42
           C88 47 84 50 78 52
           L75 76
           Q50 87 25 76 Z"
        fill="#FFFFFF"
        stroke="#718B72"
        stroke-width="4"
        stroke-linejoin="round"
    />
    <path
        d="M26 56 Q50 63 75 56"
        fill="none"
        stroke="#D9855B"
        stroke-width="4"
        stroke-linecap="round"
    />
    <path
        d="M29 67 Q50 72 71 67"
        fill="none"
        stroke="#D8E4D2"
        stroke-width="3"
        stroke-linecap="round"
    />
</svg>
"""

ICON_BOOK = """
<svg viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">
    <path d="M18 22 Q18 16 25 17 L49 23 L49 82 L24 75 Q18 73 18 67 Z"
          fill="#718B72"/>
    <path d="M51 23 L76 17 Q83 16 83 23 L83 67 Q83 73 76 75 L51 82 Z"
          fill="#D9855B"/>
    <path d="M49 23 L51 23 L51 82 L49 82 Z" fill="#526D55"/>
    <path d="M25 27 L42 31 M25 35 L42 39 M25 43 L42 47"
          stroke="#FFF8E9" stroke-width="3" stroke-linecap="round"/>
    <path d="M58 31 L75 27 M58 39 L75 35 M58 47 L75 43"
          stroke="#FFF5E9" stroke-width="3" stroke-linecap="round"/>
</svg>
"""

ICON_MONEY = """
<svg viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">
    <rect x="16" y="42" width="61" height="27" rx="5"
          fill="#7EAA79" transform="rotate(-12 16 42)"/>
    <rect x="19" y="30" width="63" height="29" rx="5"
          fill="#B6C98B" transform="rotate(8 19 30)"/>
    <rect x="22" y="35" width="57" height="19" rx="3"
          fill="#DCE8B8" transform="rotate(8 22 35)"/>
    <circle cx="51" cy="45" r="8" fill="#83A66C"/>
    <path d="M51 39 L51 51 M47 42 Q51 38 55 42 Q51 45 47 48 Q51 52 55 48"
          stroke="#F8F4DC" stroke-width="1.7" fill="none"/>
    <rect x="18" y="63" width="48" height="12" rx="4" fill="#D9855B"/>
    <circle cx="28" cy="82" r="7" fill="#E9B95F"/>
    <circle cx="46" cy="83" r="7" fill="#D99B45"/>
    <circle cx="64" cy="80" r="7" fill="#F0C875"/>
    <circle cx="28" cy="82" r="3.5" fill="#F9E6A9"/>
    <circle cx="46" cy="83" r="3.5" fill="#F9E6A9"/>
    <circle cx="64" cy="80" r="3.5" fill="#F9E6A9"/>
</svg>
"""

ICON_MEAL = """
<svg viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">
    <ellipse cx="51" cy="67" rx="35" ry="12" fill="#E9D5BD"/>
    <path d="M17 49 Q17 80 51 80 Q85 80 85 49 Z"
          fill="#FFFFFF" stroke="#D9C8B4" stroke-width="2"/>
    <ellipse cx="51" cy="49" rx="34" ry="13"
             fill="#F8E8D5" stroke="#D9C8B4" stroke-width="2"/>
    <ellipse cx="51" cy="48" rx="24" ry="8" fill="#E6B66D"/>
    <circle cx="38" cy="46" r="5" fill="#D9855B"/>
    <circle cx="51" cy="43" r="5" fill="#8DA36B"/>
    <circle cx="62" cy="48" r="5" fill="#D9855B"/>
    <path d="M35 35 L31 18 M42 35 L40 16 M70 35 L75 17"
          stroke="#B4A18C" stroke-width="3" stroke-linecap="round"/>
</svg>
"""


# =====================================================
# 4. KARTU DASHBOARD
# =====================================================

def metric_card(icon, label, value, note):
    html = (
        '<div class="metric-card">'
        '<div class="metric-art">' + icon + '</div>'
        '<div>'
        '<div class="metric-label">' + escape(label) + '</div>'
        '<div class="metric-value">' + escape(str(value)) + '</div>'
        '<div class="metric-note">' + escape(note) + '</div>'
        '</div></div>'
    )

    st.markdown(html, unsafe_allow_html=True)


# =====================================================
# 5. SESSION STATE
# =====================================================

DEFAULT_STATE = {
    "riwayat_chat": [],
    "input_bahan": "",
    "hasil_resep": [],
    "foto_diproses": None,
    "jumlah_pencarian": 0
}

for key, value in DEFAULT_STATE.items():
    if key not in st.session_state:
        st.session_state[key] = value


# =====================================================
# 6. DATABASE DAN AI
# =====================================================

@st.cache_resource
def siapkan():
    embedder = SentenceTransformer(
        "intfloat/multilingual-e5-small"
    )

    client_db = chromadb.PersistentClient(
        path=str(DB_DIR)
    )

    collection = client_db.get_or_create_collection(
        name="resep_masakan",
        metadata={"hnsw:space": "cosine"}
    )

    dokumen = []
    ids = []

    if DATA_DIR.exists():
        for file in sorted(DATA_DIR.glob("*.txt")):
            if file.name.startswith("_"):
                continue

            isi = file.read_text(
                encoding="utf-8"
            ).strip()

            if isi:
                dokumen.append(isi)
                ids.append(file.stem)

    if dokumen:
        embeddings = embedder.encode(
            ["passage: " + d for d in dokumen]
        ).tolist()

        collection.upsert(
            ids=ids,
            documents=dokumen,
            embeddings=embeddings
        )

    client_ai = genai.Client(api_key=API_KEY)

    return (
        client_ai,
        embedder,
        collection,
        len(dokumen)
    )


def deteksi_bahan(client_ai, foto):
    mime_type = (
        "image/png"
        if foto.name.lower().endswith(".png")
        else "image/jpeg"
    )

    gambar = types.Part.from_bytes(
        data=foto.getvalue(),
        mime_type=mime_type
    )

    prompt = """
    Kenali bahan makanan yang benar-benar terlihat pada foto.
    Gunakan bahasa Indonesia.
    Jangan menebak bahan yang tidak terlihat.
    Tulis nama bahan dalam bentuk daftar.
    """

    hasil = client_ai.models.generate_content(
        model=MODEL_GEMINI,
        contents=[prompt, gambar]
    )

    return hasil.text.strip()


def cari_resep(embedder, collection, bahan):
    jumlah = collection.count()

    if jumlah == 0:
        return []

    query = embedder.encode(
        ["query: resep masakan dengan bahan " + bahan]
    ).tolist()

    hasil = collection.query(
        query_embeddings=query,
        n_results=min(TOP_K, jumlah)
    )

    dokumen = hasil.get("documents", [[]])[0]
    jarak = hasil.get("distances", [[]])[0]
    ids = hasil.get("ids", [[]])[0]

    daftar = []

    for identitas, isi, distance in zip(
        ids,
        dokumen,
        jarak
    ):
        skor = 1 - distance

        if skor >= AMBANG:
            daftar.append({
                "id": identitas,
                "isi": isi,
                "skor": skor
            })

    return daftar


def buat_rekomendasi(
    client_ai,
    resep,
    bahan,
    anggaran,
    porsi,
    preferensi
):
    konteks = "\n\n".join(
        item["isi"] for item in resep
    )

    prompt = f"""
    Kamu adalah Asisten Masak Hemat, asisten AI untuk
    rekomendasi resep rumahan yang ekonomis.

    DOKUMEN RESEP:
    {konteks}

    DATA PENGGUNA:
    Bahan: {bahan}
    Anggaran: Rp{anggaran}
    Porsi: {porsi} orang
    Preferensi: {preferensi}

    ATURAN:
    1. Pilih resep paling relevan.
    2. Utamakan resep sesuai anggaran.
    3. Perhatikan preferensi pengguna.
    4. Jangan mengarang harga atau informasi gizi.
    5. Jika informasi tidak tersedia, katakan demikian.
    6. Pisahkan bahan tersedia dan bahan tambahan.
    7. Berikan instruksi memasak yang mudah dipahami.
    8. Jika tidak ada resep relevan, jelaskan dengan jujur.

    FORMAT:
    ## Rekomendasi Menu
    ## Bahan yang Dibutuhkan
    ## Cara Memasak
    ## Estimasi Biaya
    ## Informasi Gizi
    ## Sumber Resep
    """

    hasil = client_ai.models.generate_content(
        model=MODEL_GEMINI,
        contents=prompt,
        config=types.GenerateContentConfig(
            temperature=0.2
        )
    )

    return hasil.text.strip()


# =====================================================
# 7. RESET APLIKASI
# =====================================================

def reset_aplikasi():
    st.session_state.riwayat_chat = []
    st.session_state.input_bahan = ""
    st.session_state.hasil_resep = []
    st.session_state.foto_diproses = None
    st.session_state.jumlah_pencarian = 0


# =====================================================
# 8. PERSIAPAN SISTEM
# =====================================================

if not API_KEY:
    st.error(
        "GEMINI_API_KEY tidak ditemukan. "
        "Periksa file .env atau Streamlit Secrets."
    )
    st.stop()

try:
    with st.spinner("Menyiapkan sistem dapur digital..."):
        (
            client_ai,
            embedder,
            collection,
            jumlah_resep
        ) = siapkan()

except Exception as error:
    st.error("Gagal menyiapkan sistem AI dan database.")
    st.exception(error)
    st.stop()


# =====================================================
# 9. SIDEBAR
# =====================================================

with st.sidebar:

    sidebar_html = (
        '<div class="sidebar-brand">'
        '<div class="sidebar-logo">'
        + ICON_CHEF +
        '</div>'
        '<h2>Asisten Masak Hemat</h2>'
        '<p>Smart Cooking Assistant</p>'
        '</div>'
    )

    st.markdown(
        sidebar_html,
        unsafe_allow_html=True
    )

    st.divider()

    st.markdown("### Pengaturan")

    anggaran = st.number_input(
        "Anggaran maksimal (Rp)",
        min_value=0,
        value=15000,
        step=1000
    )

    porsi = st.selectbox(
        "Jumlah porsi",
        [1, 2, 3, 4, 5, 6],
        index=1
    )

    preferensi = st.multiselect(
        "Preferensi menu",
        [
            "Bebas",
            "Tanpa daging",
            "Menu berkuah",
            "Menu sederhana",
            "Menu rendah biaya"
        ],
        default=["Bebas"]
    )

    st.divider()

    st.markdown("### Status Database")

    st.markdown(
        f"""
        <div class="tip-card">
            <b>Database resep</b><br>
            {jumlah_resep} dokumen tersedia.
        </div>
        """,
        unsafe_allow_html=True
    )

    st.write("")

    if st.button(
        "Mulai Sesi Baru",
        use_container_width=True
    ):
        reset_aplikasi()
        st.rerun()

    st.write("")
    st.caption(
        "Temukan inspirasi masakan dari bahan yang tersedia."
    )


# =====================================================
# 10. HERO BANNER
# =====================================================

st.markdown("""
<div class="hero">
    <div class="hero-content">
        <div class="hero-tag">SMART COOKING ASSISTANT</div>
        <h1>Masak Lebih Cerdas,<br>Hemat Setiap Hari.</h1>
        <p>
            Temukan inspirasi masakan dari bahan yang tersedia
            di rumah. Sesuaikan anggaran dan jumlah porsi untuk
            mendapatkan rekomendasi resep yang lebih tepat.
        </p>
    </div>
</div>
""", unsafe_allow_html=True)


# =====================================================
# 11. DASHBOARD
# =====================================================

st.markdown(
    '<div class="section-title">Ringkasan Dapur</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="section-description">'
    'Informasi singkat sebelum mulai memasak.'
    '</div>',
    unsafe_allow_html=True
)

col1, col2, col3 = st.columns(3)

with col1:
    metric_card(
        ICON_BOOK,
        "Resep tersedia",
        jumlah_resep,
        "Dokumen resep"
    )

with col2:
    metric_card(
        ICON_MONEY,
        "Batas anggaran",
        f"Rp{anggaran:,}",
        "Anggaran maksimal"
    )

with col3:
    metric_card(
        ICON_MEAL,
        "Jumlah porsi",
        f"{porsi} Orang",
        "Target penyajian"
    )


# =====================================================
# 12. INPUT BAHAN
# =====================================================

st.markdown(
    '<div class="section-title">Temukan Menu Hari Ini</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="section-description">'
    'Masukkan bahan makanan melalui foto atau secara manual.'
    '</div>',
    unsafe_allow_html=True
)

tab_foto, tab_manual = st.tabs([
    "Deteksi dari Foto",
    "Input Manual"
])

with tab_foto:

    st.markdown(
        '<div class="surface-heading">'
        'Kenali bahan dari gambar'
        '</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="surface-caption">'
        'Unggah foto bahan makanan dengan pencahayaan yang cukup.'
        '</div>',
        unsafe_allow_html=True
    )

    foto = st.file_uploader(
        "Pilih foto bahan makanan",
        type=["jpg", "jpeg", "png"],
        key="upload_foto"
    )

    if foto is not None:

        st.image(
            foto,
            caption="Foto bahan makanan",
            width=350
        )

        if st.button(
            "Identifikasi Bahan",
            use_container_width=True
        ):
            try:
                with st.spinner("Mengenali bahan makanan..."):
                    hasil_deteksi = deteksi_bahan(
                        client_ai,
                        foto
                    )

                st.session_state.input_bahan = hasil_deteksi
                st.session_state.foto_diproses = foto.name

                st.success("Bahan berhasil dikenali.")
                st.rerun()

            except Exception as error:
                st.error("Gagal memproses foto.")
                st.exception(error)

    if st.session_state.foto_diproses:
        st.caption(
            f"Foto terakhir: {st.session_state.foto_diproses}"
        )

with tab_manual:

    st.markdown(
        '<div class="surface-heading">'
        'Masukkan bahan secara manual'
        '</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="surface-caption">'
        'Tuliskan bahan yang tersedia di dapurmu.'
        '</div>',
        unsafe_allow_html=True
    )

bahan = st.text_area(
    "Daftar bahan makanan",
    key="input_bahan",
    height=115,
    placeholder=(
        "Contoh: Telur, nasi, bawang merah, "
        "bawang putih, cabai, kecap."
    )
)


# =====================================================
# 13. PROSES REKOMENDASI
# =====================================================

if st.button(
    "Temukan Rekomendasi Resep",
    type="primary",
    use_container_width=True
):

    if not bahan.strip():
        st.warning(
            "Masukkan bahan makanan terlebih dahulu."
        )

    elif anggaran <= 0:
        st.warning(
            "Anggaran harus lebih dari Rp0."
        )

    elif not preferensi:
        st.warning(
            "Pilih preferensi makanan terlebih dahulu."
        )

    else:
        try:
            with st.spinner(
                "Mencari resep yang paling sesuai..."
            ):

                hasil_resep = cari_resep(
                    embedder,
                    collection,
                    bahan.strip()
                )

                st.session_state.hasil_resep = hasil_resep
                st.session_state.jumlah_pencarian += 1

                if not hasil_resep:
                    jawaban = (
                        "## Belum ditemukan resep yang sesuai\n\n"
                        "Belum ada dokumen resep yang cukup relevan "
                        "dengan bahan tersebut. Coba tambahkan atau "
                        "periksa kembali daftar bahan."
                    )

                else:
                    jawaban = buat_rekomendasi(
                        client_ai,
                        hasil_resep,
                        bahan.strip(),
                        anggaran,
                        porsi,
                        ", ".join(preferensi)
                    )

            st.session_state.riwayat_chat.append({
                "role": "user",
                "content": (
                    f"**Bahan:** {bahan.strip()}\n\n"
                    f"**Anggaran:** Rp{anggaran:,}\n\n"
                    f"**Porsi:** {porsi} orang\n\n"
                    f"**Preferensi:** {', '.join(preferensi)}"
                )
            })

            st.session_state.riwayat_chat.append({
                "role": "assistant",
                "content": jawaban
            })

        except Exception as error:
            st.error("Gagal membuat rekomendasi resep.")
            st.exception(error)


# =====================================================
# 14. HASIL REKOMENDASI
# =====================================================

if st.session_state.riwayat_chat:

    st.divider()

    st.markdown(
        '<div class="section-title">Hasil Rekomendasi</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-description">'
        'Hasil pencarian berdasarkan bahan dan pengaturan yang dipilih.'
        '</div>',
        unsafe_allow_html=True
    )

    for pesan in st.session_state.riwayat_chat:

        with st.chat_message(pesan["role"]):
            st.markdown(pesan["content"])

    if st.session_state.hasil_resep:

        with st.expander(
            "Lihat sumber resep dari database"
        ):

            for nomor, item in enumerate(
                st.session_state.hasil_resep,
                start=1
            ):
                st.markdown(
                    f"**{nomor}. {item['id']}**"
                )

                st.caption(
                    f"Kemiripan: {item['skor']:.2%}"
                )

                st.write(item["isi"])
                st.divider()


# =====================================================
# 15. INFORMASI SISTEM
# =====================================================

st.divider()

with st.expander("Tentang teknologi aplikasi"):

    left, right = st.columns(2)

    with left:

        st.markdown("**Gemini AI**")

        st.write(
            "Membantu mengenali bahan makanan dari foto "
            "dan menyusun rekomendasi resep."
        )

        st.markdown("**Sentence Transformers**")

        st.write(
            "Mengubah teks menjadi embedding untuk "
            "pencarian berdasarkan kemiripan makna."
        )

    with right:

        st.markdown("**ChromaDB**")

        st.write(
            "Menyimpan embedding dan dokumen resep "
            "sebagai basis pengetahuan."
        )

        st.markdown("**Retrieval-Augmented Generation**")

        st.write(
            "Menggabungkan pencarian dokumen dan generasi "
            "jawaban menggunakan AI."
        )


# =====================================================
# 16. FOOTER
# =====================================================

st.markdown("""
<div class="footer">
    <b>ASISTEN MASAK HEMAT</b><br>
    Smart Cooking Assistant · Powered by AI<br><br>
    Membantu memasak lebih praktis dan ekonomis.
</div>
""", unsafe_allow_html=True)
