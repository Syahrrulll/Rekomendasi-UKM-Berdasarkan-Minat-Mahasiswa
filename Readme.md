# Smart Kampus: Sistem Rekomendasi UKM Berdasarkan Minat Mahasiswa 

Aplikasi web cerdas ini dirancang untuk membantu mahasiswa menemukan Unit Kegiatan Mahasiswa (UKM) yang paling sesuai dengan minat dan bakat mereka. Alih-alih memilih dari daftar yang panjang secara manual, mahasiswa cukup menceritakan minat mereka dalam bentuk teks bebas, dan **Artificial Intelligence** akan menganalisis kecocokannya.

Sistem ini menggunakan pendekatan **Natural Language Processing (NLP)** dengan metode **Content-Based Filtering** (memanfaatkan *TF-IDF Vectorizer* dan *Cosine Similarity*).

##  Fitur Utama

- **AI-Powered NLP Recommendation**: Menganalisis teks masukan mahasiswa, melakukan *stemming* bahasa Indonesia (dengan Sastrawi), dan mencocokkannya dengan deskripsi visi-misi UKM.
- **Premium UI/UX**: Antarmuka modern dengan gaya *Glassmorphism* dan dukungan *Dark Mode* yang responsif di berbagai perangkat.
- **Admin Dashboard**: Tampilan visualisasi sederhana untuk melihat statistik pencarian dan tren minat mahasiswa.
- **RESTful API**: Menyediakan endpoint API yang dapat dikonsumsi oleh aplikasi pihak ketiga (misalnya aplikasi mobile Android/iOS).


## Stack Teknologi

- **Backend**: Python 3.x, Flask, SQLAlchemy (SQLite)
- **Machine Learning / NLP**: `scikit-learn` (TF-IDF, Cosine Similarity), `Sastrawi` (Stemming Bahasa Indonesia)
- **Frontend**: HTML5, Vanilla CSS3, Vanilla JavaScript (Jinja2 Templates)

## Cara Menjalankan (Local Development)

Disarankan untuk menggunakan **Virtual Environment** agar dependency tidak bercampur dengan aplikasi Python Anda yang lain.

1. **Clone repository ini** (atau pastikan Anda berada di root folder proyek).
2. **Buat dan aktifkan Virtual Environment**:
   ```bash
   # Windows
   python -m venv venv
   .\venv\Scripts\activate
   
   # macOS/Linux
   python3 -m venv venv
   source venv/bin/activate
   ```
3. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
4. **Jalankan Aplikasi Flask**:
   ```bash
   python run.py
   ```
5. **Buka di Browser**:
   Navigasikan ke **http://127.0.0.1:5000**. Database `app.db` akan dibuat secara otomatis di root folder.

## 🌐 Dokumentasi API

Sistem ini juga dilengkapi dengan API ringan yang memproses data berbasis JSON.

### 1. Ambil Semua Daftar UKM
- **Endpoint**: `GET /api/ukm`
- **Response**: Array of JSON berisi id, nama, kategori, dan deskripsi masing-masing UKM.

### 2. Dapatkan Rekomendasi (NLP)
- **Endpoint**: `POST /api/recommend`
- **Payload**:
  ```json
  {
    "interest_text": "Saya suka membuat website dan tertarik dengan artificial intelligence."
  }
  ```
- **Response**: Array of JSON berisi Top-3 UKM yang memiliki tingkat kemiripan (Cosine Similarity) tertinggi beserta persentase skornya.

---
*Dibuat untuk mempermudah layanan kemahasiswaan.*
