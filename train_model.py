import json
import os
import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from Sastrawi.Stemmer.StemmerFactory import StemmerFactory
import re

def preprocess_text(text):
    if not text:
        return ""
    text = text.lower()
    # Menghapus karakter selain huruf
    text = re.sub(r'[^a-zA-Z\s]', '', text)
    
    # Stemming menggunakan Sastrawi
    factory = StemmerFactory()
    stemmer = factory.create_stemmer()
    text = stemmer.stem(text)
    
    return text

def train():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    json_path = os.path.join(base_dir, "data", "ukm_data.json")
    
    if not os.path.exists(json_path):
        print(f"Error: Data {json_path} tidak ditemukan.")
        print("Harap jalankan python data_processor.py terlebih dahulu.")
        return
        
    print("Membaca data UKM dari JSON...")
    with open(json_path, 'r', encoding='utf-8') as f:
        ukm_list = json.load(f)
        
    ukm_ids = []
    ukm_names = []
    ukm_categories = []
    ukm_descriptions = [] # Untuk training (berisi jurusan, angkatan, dsb)
    ukm_ui_descriptions = [] # Deskripsi bersih untuk ditampilkan ke UI
    
    print("Melakukan preprocessing teks untuk training (membutuhkan beberapa detik)...")
    for ukm in ukm_list:
        ukm_ids.append(ukm["id"])
        ukm_names.append(ukm["ukm_name"])
        ukm_categories.append(ukm["category"])
        ukm_ui_descriptions.append(ukm["description"])
        
        # Menggunakan kolom nlp_profile jika ada (karena lebih kaya keyword), jika tidak gunakan deskripsi
        profile_text = ukm.get("nlp_profile", ukm["description"])
        preprocessed_desc = preprocess_text(profile_text)
        ukm_descriptions.append(preprocessed_desc)
        
    print("Melatih model TF-IDF...")
    tfidf = TfidfVectorizer()
    ukm_tfidf_matrix = tfidf.fit_transform(ukm_descriptions)
    
    print("Menyimpan model ke folder 'model'...")
    model_dir = os.path.join(base_dir, "model")
    os.makedirs(model_dir, exist_ok=True)
    
    # Menyimpan TF-IDF Vectorizer
    joblib.dump(tfidf, os.path.join(model_dir, "tfidf_vectorizer.pkl"))
    
    # Menyimpan TF-IDF Matrix hasil transformasi
    joblib.dump(ukm_tfidf_matrix, os.path.join(model_dir, "ukm_tfidf_matrix.pkl"))
    
    # Menyimpan metadata untuk mapping saat prediksi
    metadata = {
        "ids": ukm_ids,
        "names": ukm_names,
        "categories": ukm_categories,
        "descriptions": ukm_ui_descriptions
    }
    joblib.dump(metadata, os.path.join(model_dir, "ukm_metadata.pkl"))
    
    print("\nSELESAI! Model berhasil dilatih dan disimpan (Exported) ke format .pkl")
    print("Aplikasi sekarang tidak perlu melatih ulang data dari nol setiap ada request.")

if __name__ == "__main__":
    train()
