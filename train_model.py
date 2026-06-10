import json
import os
import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from Sastrawi.Stemmer.StemmerFactory import StemmerFactory
import re

# =============================================================================
# Preprocessing (harus sama dengan nlp_engine.py)
# =============================================================================

# Inisialisasi stemmer sekali saja
_factory = StemmerFactory()
_stemmer = _factory.create_stemmer()

STOPWORDS_TRAIN = {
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


def preprocess_for_training(text):
    """
    Preprocessing untuk training: lowercase → hapus noise → hapus stopword → stemming.
    Stemming dilakukan hanya saat training (bukan saat inference real-time).
    """
    if not text:
        return ""
    text = text.lower()
    # Hapus karakter non-alfabet (kecuali spasi)
    text = re.sub(r'[^a-zA-Z\s]', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    
    # Hapus stopword
    words = [w for w in text.split() if w not in STOPWORDS_TRAIN and len(w) > 2]
    text  = " ".join(words)
    
    # Stemming
    text = _stemmer.stem(text)
    return text


def train():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    json_path = os.path.join(base_dir, "data", "ukm_data.json")

    if not os.path.exists(json_path):
        print(f"Error: {json_path} tidak ditemukan.")
        print("Jalankan: python data_processor.py terlebih dahulu.")
        return

    print("Membaca data UKM dari JSON...")
    with open(json_path, 'r', encoding='utf-8') as f:
        ukm_list = json.load(f)

    ukm_ids          = []
    ukm_names        = []
    ukm_categories   = []
    ukm_keywords     = []
    ukm_ui_desc      = []
    ukm_descriptions = []   # untuk training TF-IDF

    print("Melakukan preprocessing teks untuk training...")
    for ukm in ukm_list:
        ukm_ids.append(ukm["id"])
        ukm_names.append(ukm["ukm_name"])
        ukm_categories.append(ukm["category"])
        ukm_keywords.append(ukm.get("keywords", []))
        ukm_ui_desc.append(ukm["description"])

        # Gunakan nlp_profile (responden + keyword boost) untuk TF-IDF
        profile_text    = ukm.get("nlp_profile", ukm["description"])
        preprocessed    = preprocess_for_training(profile_text)
        ukm_descriptions.append(preprocessed)

    print("Melatih model TF-IDF (parameter dioptimalkan untuk dataset kecil)...")
    tfidf = TfidfVectorizer(
        ngram_range=(1, 2),    # Unigram + Bigram: tangkap frasa "bahasa asing", "bela diri"
        min_df=1,              # Jaga semua term (dataset kecil)
        max_df=0.90,           # Buang term yang muncul di > 90% dokumen (terlalu umum)
        sublinear_tf=True,     # Gunakan log(tf) — lebih robust untuk frekuensi tinggi
        analyzer='word',
        token_pattern=r'\b[a-zA-Z]{2,}\b'  # Minimal 2 huruf per token
    )
    ukm_tfidf_matrix = tfidf.fit_transform(ukm_descriptions)

    print(f"Vocabulary size: {len(tfidf.vocabulary_)} terms")
    print(f"Matrix shape   : {ukm_tfidf_matrix.shape}")

    # =========================================================================
    # Simpan semua model
    # =========================================================================
    model_dir = os.path.join(base_dir, "model")
    os.makedirs(model_dir, exist_ok=True)

    joblib.dump(tfidf, os.path.join(model_dir, "tfidf_vectorizer.pkl"))
    joblib.dump(ukm_tfidf_matrix, os.path.join(model_dir, "ukm_tfidf_matrix.pkl"))

    metadata = {
        "ids"         : ukm_ids,
        "names"       : ukm_names,
        "categories"  : ukm_categories,
        "descriptions": ukm_ui_desc,
        "keywords"    : ukm_keywords,     # untuk hybrid keyword scoring
    }
    joblib.dump(metadata, os.path.join(model_dir, "ukm_metadata.pkl"))

    print("\nSELESAI! Model berhasil dilatih dan disimpan.")
    print(f"   >> model/tfidf_vectorizer.pkl")
    print(f"   >> model/ukm_tfidf_matrix.pkl")
    print(f"   >> model/ukm_metadata.pkl")
    print("\nRingkasan UKM:")
    for ukm in ukm_list:
        print(f"   [{ukm['id']:>2}] {ukm['ukm_name']:<40} (responden: {ukm.get('responden_count', 0)})")


if __name__ == "__main__":
    train()
