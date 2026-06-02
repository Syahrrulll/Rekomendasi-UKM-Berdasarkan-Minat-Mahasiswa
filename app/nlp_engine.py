from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from Sastrawi.Stemmer.StemmerFactory import StemmerFactory
import re
from .models import UkmProfile

# Inisialisasi Sastrawi stemmer
factory = StemmerFactory()
stemmer = factory.create_stemmer()

def preprocess_text(text):
    if not text:
        return ""
    # Case folding & hilangkan karakter khusus
    text = str(text).lower()
    text = re.sub(r'[^a-z0-9\s]', ' ', text)
    # Stemming
    text = stemmer.stem(text)
    return text

def get_recommendations(user_interest, top_k=3):
    # Ambil semua data UKM
    ukm_list = UkmProfile.query.all()
    if not ukm_list:
        return []

    # Persiapkan dokumen korpus
    ukm_ids = []
    ukm_names = []
    ukm_categories = []
    ukm_descriptions = []

    for ukm in ukm_list:
        ukm_ids.append(ukm.id)
        ukm_names.append(ukm.ukm_name)
        ukm_categories.append(ukm.category)
        # Preprocess deskripsi UKM
        preprocessed_desc = preprocess_text(ukm.description)
        ukm_descriptions.append(preprocessed_desc)

    # Preprocess input minat pengguna
    preprocessed_interest = preprocess_text(user_interest)
    
    # Masukkan input user sebagai dokumen terakhir untuk vektorisasi bersama
    corpus = ukm_descriptions + [preprocessed_interest]
    
    # TF-IDF Vectorization
    vectorizer = TfidfVectorizer(stop_words='english') # Bisa diganti daftar stopword ID jika perlu
    tfidf_matrix = vectorizer.fit_transform(corpus)
    
    # Pisahkan vektor UKM dan vektor User
    ukm_vectors = tfidf_matrix[:-1]
    user_vector = tfidf_matrix[-1]
    
    # Hitung Cosine Similarity
    similarities = cosine_similarity(user_vector, ukm_vectors).flatten()
    
    # Ambil index dengan similarity tertinggi (Top K)
    top_indices = similarities.argsort()[-top_k:][::-1]
    
    results = []
    for idx in top_indices:
        if similarities[idx] > 0: # Hanya rekomendasikan yang ada kemiripan
            results.append({
                'id': ukm_ids[idx],
                'ukm_name': ukm_names[idx],
                'category': ukm_categories[idx],
                'similarity_score': round(float(similarities[idx]), 3)
            })
            
    return results
