import os
import joblib
from sklearn.metrics.pairwise import cosine_similarity
from Sastrawi.Stemmer.StemmerFactory import StemmerFactory
import re

base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
model_dir = os.path.join(base_dir, 'model')
# Trigger hot reload

# Load Pre-trained models safely
try:
    tfidf = joblib.load(os.path.join(model_dir, 'tfidf_vectorizer.pkl'))
    ukm_tfidf_matrix = joblib.load(os.path.join(model_dir, 'ukm_tfidf_matrix.pkl'))
    ukm_metadata = joblib.load(os.path.join(model_dir, 'ukm_metadata.pkl'))
except FileNotFoundError:
    print("WARNING: Model files not found. Run 'python train_model.py' first.")
    tfidf = None
    ukm_tfidf_matrix = None
    ukm_metadata = None

factory = StemmerFactory()
stemmer = factory.create_stemmer()

def preprocess_text(text):
    if not text:
        return ""
    text = text.lower()
    # Menghapus karakter selain huruf
    text = re.sub(r'[^a-zA-Z\s]', '', text)
    # Stemming
    text = stemmer.stem(text)
    return text

def get_recommendations(interest_text, top_k=3):
    if tfidf is None or ukm_tfidf_matrix is None or ukm_metadata is None:
        return []
        
    # Preprocess input minat pengguna
    preprocessed_input = preprocess_text(interest_text)
    
    # 1. Transform input menggunakan model TF-IDF yang sudah dilatih (TIDAK FIT ULANG)
    user_tfidf = tfidf.transform([preprocessed_input])
    
    # 2. Hitung Cosine Similarity dengan matriks UKM yang sudah tersimpan di memori
    cosine_sim = cosine_similarity(user_tfidf, ukm_tfidf_matrix).flatten()
    
    # 3. Ambil top_k indeks dengan kemiripan tertinggi
    top_indices = cosine_sim.argsort()[-top_k:][::-1]
    
    recommendations = []
    for idx in top_indices:
        sim_score = float(cosine_sim[idx])
        if sim_score > 0:
            recommendations.append({
                'id': ukm_metadata['ids'][idx],
                'ukm_name': ukm_metadata['names'][idx],
                'category': ukm_metadata['categories'][idx],
                'description': ukm_metadata['descriptions'][idx],
                'similarity_score': sim_score
            })
            
    return recommendations
