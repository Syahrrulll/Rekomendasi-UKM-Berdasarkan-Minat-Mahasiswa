import os
import re
import joblib
from sklearn.metrics.pairwise import cosine_similarity
from Sastrawi.Stemmer.StemmerFactory import StemmerFactory

base_dir  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
model_dir = os.path.join(base_dir, 'model')

# =============================================================================
# Preprocessing (konsisten dengan train_model.py)
# =============================================================================

_factory = StemmerFactory()
_stemmer = _factory.create_stemmer()

STOPWORDS = {
    "yang", "dan", "di", "ke", "dari", "ini", "itu", "atau", "dengan",
    "untuk", "pada", "adalah", "dalam", "tidak", "saya", "anda", "kita",
    "kami", "mereka", "ia", "dia", "se", "ter", "me", "kan", "an",
    "jika", "maka", "namun", "tetapi", "tapi", "karena", "sehingga",
    "agar", "supaya", "oleh", "akan", "sudah", "telah", "bisa", "dapat",
    "harus", "perlu", "lebih", "sangat", "juga", "lain", "setiap",
    "selain", "serta", "pula", "ada", "saat", "waktu", "baru", "kali",
    "hal", "bagi", "antara", "setelah", "sebelum", "ketika", "selama",
    "sedang", "baik", "saja", "itu", "ini", "nya", "lah", "pun",
    "melalui", "secara", "seperti", "sama", "jadi", "juga", "bahkan",
    "sudah", "masih", "belum", "bukan", "tanpa", "sebuah", "setiap",
    "berbagai", "banyak", "beberapa", "semua", "hanya", "biasa", "selalu",
    "ingin", "mau", "mungkin", "tentu", "memang", "tentang", "sebagai",
    "sering", "kadang", "terkadang", "biasanya", "jarang", "hampir",
    "sekarang", "nanti", "kemarin", "hari", "bulan", "tahun", "kampus",
    "mahasiswa", "universitas", "perkuliahan", "kuliah", "jurusan"
}

SLANG_DICT = {
    "ndd": "", "nda": "", "ndada": "", "gak": "tidak", "gk": "tidak",
    "ga": "tidak", "ngga": "tidak", "nggak": "tidak",
    "sm": "sama", "bgt": "banget", "bkn": "bukan",
    "karna": "karena", "jg": "juga", "aja": "saja", "doang": "saja",
    "msh": "masih", "jd": "jadi", "yg": "yang", "dg": "dengan",
    "dgn": "dengan", "dr": "dari", "utk": "untuk", "buat": "untuk",
    "temen": "teman", "tmn": "teman", "org": "orang", "byk": "banyak",
    "kyk": "seperti", "kayak": "seperti", "km": "kamu", "lo": "kamu",
    "gue": "saya", "gw": "saya", "w": "saya", "sy": "saya",
    "mabar": "main bersama", "ml": "mobile legends", "ff": "free fire",
    "ngoding": "coding", "ngode": "coding", "koding": "coding",
    "nonton": "menonton", "nobar": "nonton bersama",
    "jalan2": "jalan jalan", "jalanjalan": "jalan jalan",
    "nongkrong": "berkumpul", "nongki": "berkumpul", "ngumpul": "berkumpul",
    "rebahan": "istirahat", "main": "bermain", "maen": "bermain",
    "gaming": "bermain game", "bola": "sepak bola", "futsal": "sepak bola",
    "badminton": "bulu tangkis", "joging": "jogging", "jog": "jogging",
    "muncak": "mendaki gunung", "hiking": "mendaki", "trekking": "mendaki",
    "volunteer": "relawan", "volunteeran": "relawan",
    "healing": "refreshing", "drakor": "drama korea",
    "foto": "fotografi", "edit": "editing",
    "cari duit": "bekerja", "cari duid": "bekerja",
}


def normalize_slang(text):
    words = text.split()
    result = []
    for word in words:
        normalized = SLANG_DICT.get(word.lower(), word)
        if normalized:
            result.append(normalized)
    return " ".join(result)


def preprocess_text(text):
    """Pipeline preprocessing: clean → normalize → stopword → stem"""
    if not text:
        return ""
    text = text.lower()
    text = re.sub(r'http\S+', '', text)
    text = re.sub(r'#\w+', '', text)
    text = re.sub(r'[^a-zA-Z\s]', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    text = normalize_slang(text)
    words = [w for w in text.split() if w not in STOPWORDS and len(w) > 2]
    text  = " ".join(words)
    text  = _stemmer.stem(text)
    return text


# =============================================================================
# Load model (sekali saat startup)
# =============================================================================
try:
    tfidf            = joblib.load(os.path.join(model_dir, 'tfidf_vectorizer.pkl'))
    ukm_tfidf_matrix = joblib.load(os.path.join(model_dir, 'ukm_tfidf_matrix.pkl'))
    ukm_metadata     = joblib.load(os.path.join(model_dir, 'ukm_metadata.pkl'))
    print("[NLP Engine] Model loaded successfully.")
except FileNotFoundError:
    print("[NLP Engine] WARNING: Model files not found. Run 'python train_model.py' first.")
    tfidf = ukm_tfidf_matrix = ukm_metadata = None


# =============================================================================
# Hybrid Keyword Scoring
# =============================================================================

def _keyword_score(user_text_lower, keywords):
    """
    Amplified keyword matching: setiap keyword yang cocok memberi kontribusi besar.
    Formula: min(found * (1.0 / sqrt(len(keywords))), 1.0)
    Contoh: 1 match dari 48 kw → 1 * (1/6.9) ≈ 0.14
            2 match dari 48 kw → 2 * 0.14 ≈ 0.29 (capped 1.0)
    """
    if not keywords:
        return 0.0
    found = sum(1 for kw in keywords if kw.lower() in user_text_lower)
    if found == 0:
        return 0.0
    # Amplify: setiap match yang ada bernilai signifikan, bukan proporsional semata
    n = len(keywords)
    import math
    score = found * (1.0 / math.sqrt(n))
    return min(score, 1.0)


# =============================================================================
# Fungsi Rekomendasi Utama
# =============================================================================

def get_recommendations(interest_text, top_k=5):
    """
    Rekomendasi UKM menggunakan Hybrid Scoring:
        final_score = (0.65 × cosine_similarity) + (0.35 × keyword_match_score)

    Args:
        interest_text (str): Teks minat pengguna
        top_k (int)        : Jumlah rekomendasi yang dikembalikan

    Returns:
        list[dict]: Daftar UKM yang direkomendasikan beserta skor
    """
    if tfidf is None or ukm_tfidf_matrix is None or ukm_metadata is None:
        return []

    # Preprocessing input user
    preprocessed_input = preprocess_text(interest_text)
    user_text_lower    = interest_text.lower()   # untuk keyword matching (raw)

    if not preprocessed_input.strip():
        return []

    # === 1. TF-IDF Cosine Similarity ===
    user_tfidf = tfidf.transform([preprocessed_input])
    cosine_sim = cosine_similarity(user_tfidf, ukm_tfidf_matrix).flatten()

    # === 2. Keyword Matching Score ===
    keywords_list = ukm_metadata.get('keywords', [[] for _ in ukm_metadata['ids']])

    hybrid_scores = []
    for i, (cos_score, keywords) in enumerate(zip(cosine_sim, keywords_list)):
        kw_score   = _keyword_score(user_text_lower, keywords)
        # Hybrid: bobot seimbang — TF-IDF untuk konteks + keyword untuk sinyal eksplisit
        # keyword_score punya bobot lebih besar karena lebih akurat untuk input singkat
        final_score = (0.55 * float(cos_score)) + (0.45 * kw_score)
        hybrid_scores.append(final_score)

    # === 3. Ranking & Filter ===
    top_indices = sorted(range(len(hybrid_scores)),
                         key=lambda i: hybrid_scores[i],
                         reverse=True)[:top_k]

    recommendations = []
    for idx in top_indices:
        score = hybrid_scores[idx]
        if score > 0:
            recommendations.append({
                'id'              : ukm_metadata['ids'][idx],
                'ukm_name'        : ukm_metadata['names'][idx],
                'category'        : ukm_metadata['categories'][idx],
                'description'     : ukm_metadata['descriptions'][idx],
                'similarity_score': round(score, 4),
                'cosine_score'    : round(float(cosine_sim[idx]), 4),
                'keyword_score'   : round(_keyword_score(user_text_lower,
                                           keywords_list[idx]), 4),
            })

    return recommendations
