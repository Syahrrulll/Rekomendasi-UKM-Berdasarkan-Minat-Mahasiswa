import csv
import json
import os
import re

# =============================================================================
# Kamus Normalisasi Slang Bahasa Indonesia & Singkatan Umum
# =============================================================================
SLANG_DICT = {
    "ndd": "", "nda": "", "ndada": "", "gak": "tidak", "gk": "tidak",
    "ga": "tidak", "ngga": "tidak", "nggak": "tidak", "tdk": "tidak",
    "tdk": "tidak", "blm": "belum", "sdh": "sudah", "udah": "sudah",
    "udh": "sudah", "sm": "sama", "bgt": "banget", "bkn": "bukan",
    "krn": "karena", "karna": "karena", "kpn": "kapan", "jg": "juga",
    "aja": "saja", "doang": "saja", "msh": "masih", "jd": "jadi",
    "yg": "yang", "dg": "dengan", "dgn": "dengan", "dr": "dari",
    "utk": "untuk", "u": "untuk", "buat": "untuk", "temen": "teman",
    "tmn": "teman", "org": "orang", "orng": "orang", "byk": "banyak",
    "bnyk": "banyak", "kyk": "kayak", "kek": "seperti", "kayak": "seperti",
    "km": "kamu", "lo": "kamu", "gue": "saya", "gw": "saya", "w": "saya",
    "sy": "saya", "aq": "saya", "q": "saya", "sya": "saya",
    "lagi": "sedang", "lagi2": "sedang", "lg": "sedang",
    "mabar": "main bersama", "ml": "mobile legends", "ff": "free fire",
    "ngoding": "coding", "ngode": "coding", "koding": "coding",
    "nonton": "menonton", "ntn": "menonton", "nobar": "nonton bersama",
    "makan": "makan", "makann": "makan", "mkn": "makan", "kulineran": "makan",
    "jalan2": "jalan jalan", "jalanjalan": "jalan jalan",
    "nongkrong": "berkumpul", "nongki": "berkumpul", "ngumpul": "berkumpul",
    "gabut": "tidak ada kegiatan", "rebahan": "istirahat", "tidur2an": "istirahat",
    "main": "bermain", "maen": "bermain", "gaming": "bermain game",
    "bola": "sepak bola", "futsal": "sepak bola",
    "badminton": "bulu tangkis", "tenis": "tenis meja",
    "joging": "jogging", "joging": "jogging", "jog": "jogging",
    "muncak": "mendaki gunung", "hiking": "mendaki", "trekking": "mendaki",
    "volunteer": "relawan", "volunteeran": "relawan", "baksos": "bakti sosial",
    "healing": "refreshing", "refreshing": "refreshing",
    "drakor": "drama korea", "anime": "animasi jepang",
    "foto": "fotografi", "vlog": "video blog", "edit": "editing",
    "cari duid": "bekerja", "cari duit": "bekerja", "kerja": "bekerja",
    "ldk": "latihan dasar kepemimpinan", "ospek": "orientasi",
    "mhs": "mahasiswa", "kampus": "universitas",
    "ci": "ci", "bro": "", "guys": "",
    "hehe": "", "haha": "", "wkwk": "", "xixi": "",
    "keren": "bagus", "mantap": "bagus", "gacor": "bagus",
    "penasaran": "ingin tahu", "mau saja": "ingin mencoba",
}

# Stopword Bahasa Indonesia yang TIDAK relevan untuk profil minat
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


def normalize_slang(text):
    """Normalisasi kata slang dan singkatan"""
    words = text.split()
    result = []
    for word in words:
        normalized = SLANG_DICT.get(word.lower(), word)
        if normalized:
            result.append(normalized)
    return " ".join(result)


def clean_text(text):
    """Membersihkan teks: lowercase, hapus karakter tidak penting"""
    if not isinstance(text, str):
        return ""
    text = text.lower().strip()
    # Hapus URL, angka, tanda baca berlebihan
    text = re.sub(r'http\S+', '', text)
    text = re.sub(r'#\w+', '', text)      # hashtag
    text = re.sub(r'@\w+', '', text)      # mention
    text = re.sub(r'[^\w\s]', ' ', text)  # karakter khusus jadi spasi
    text = re.sub(r'\d+', '', text)       # hapus angka
    text = re.sub(r'\s+', ' ', text).strip()
    return text


def remove_stopwords(text):
    """Hapus stopword"""
    words = text.split()
    return " ".join(w for w in words if w not in STOPWORDS and len(w) > 1)


def preprocess_text(text):
    """Pipeline preprocessing lengkap"""
    if not text:
        return ""
    text = clean_text(text)
    text = normalize_slang(text)
    text = remove_stopwords(text)
    # Hapus duplikasi spasi lagi setelah semua proses
    text = re.sub(r'\s+', ' ', text).strip()
    return text


def parse_ukm_ids(ukm_str):
    """
    Parse string UKM menjadi list integer ID.
    Handle berbagai format: "15", "1,2,5", "12.", "ndd", "tidak ada", "-", dll.
    """
    if not isinstance(ukm_str, str):
        return []
    
    ukm_str = ukm_str.strip()
    
    # Skip jelas tidak valid
    invalid_patterns = [
        "tidak ada", "nda", "ndd", "ndada", "tidak", "tidak ikut",
        "belum", "blm", "belum ada", "gak", "ga", "tidak ada kegiatan",
        "-", ".", "..", "n/a", "none", "no", "lari", "olahraga kayak badminton",
        "mapsurcom fhil", "bahasa asing", "ukm olahraga", "ukm marcing band",
        "ukm kewira dan mahacala", "kewirausahaan", "ukm ukki uho",
        "ukm pramuka", "1. kewirausahaan", "nomor 1 dan nomor 5"
    ]
    
    lower = ukm_str.lower()
    if any(pat in lower for pat in invalid_patterns[:15]):  # only clear invalids
        return []
    
    # Coba ekstrak angka 1-16 dari string
    numbers = re.findall(r'\b(1[0-6]|[1-9])\b', ukm_str)
    
    valid_ids = []
    for n in numbers:
        uid = int(n)
        if 1 <= uid <= 16:
            valid_ids.append(uid)
    
    return list(set(valid_ids))  # deduplikasi


def process_data():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Daftar master UKM
    ukm_list = [
        {"id": 1,  "ukm_name": "UKM Kewirausahaan",               "category": "Kewirausahaan"},
        {"id": 2,  "ukm_name": "UKM Bahasa Asing",                 "category": "Pendidikan"},
        {"id": 3,  "ukm_name": "UKM Penalaran",                    "category": "Pendidikan"},
        {"id": 4,  "ukm_name": "UKM KSR PMI",                      "category": "Kesehatan & Sosial"},
        {"id": 5,  "ukm_name": "UKM Seni",                         "category": "Seni & Budaya"},
        {"id": 6,  "ukm_name": "UKM Selam",                        "category": "Olahraga & Alam"},
        {"id": 7,  "ukm_name": "UKM SAR",                          "category": "Kemanusiaan"},
        {"id": 8,  "ukm_name": "UKM Pramuka",                      "category": "Kepemudaan"},
        {"id": 9,  "ukm_name": "UKM Pencak Silat UHO",             "category": "Olahraga Beladiri"},
        {"id": 10, "ukm_name": "UKM Ketahanan Nasional",           "category": "Kepemudaan"},
        {"id": 11, "ukm_name": "UKM Mahacala",                     "category": "Pencinta Alam"},
        {"id": 12, "ukm_name": "UKM Langkoe Diving Club (LDC)",   "category": "Olahraga & Alam"},
        {"id": 13, "ukm_name": "UKM Marching Band",                "category": "Seni & Budaya"},
        {"id": 14, "ukm_name": "UKM Jurnalistik",                  "category": "Jurnalistik"},
        {"id": 15, "ukm_name": "UKM Fotografi",                    "category": "Seni & Budaya"},
        {"id": 16, "ukm_name": "UKM Google Developer Student Clubs","category": "Sains & Teknologi"},
    ]

    # Load keyword dictionary
    keywords_path = os.path.join(base_dir, "data", "ukm_keywords.json")
    with open(keywords_path, "r", encoding="utf-8") as f:
        ukm_keywords_data = json.load(f)

    # Inisialisasi profil UKM - kumpulkan teks dari responden
    ukm_profiles = {u["id"]: {"name": u["ukm_name"], "texts": []} for u in ukm_list}

    # =========================================================================
    # Baca Data_UKM.csv (sumber utama)
    # =========================================================================
    csv_path = os.path.join(base_dir, "data", "Data_UKM.csv")
    
    print(f"Membaca data dari: {csv_path}")
    total_rows = 0
    valid_rows = 0
    skipped_rows = 0

    with open(csv_path, mode="r", encoding="utf-8") as f:
        reader = csv.reader(f)
        
        # Skip header multi-baris hingga baris Timestamp pertama data
        header_done = False
        for row in reader:
            if row and row[0].startswith("Timestamp"):
                header_done = True
                break  # selesai skip header
        
        if not header_done:
            print("WARNING: Header tidak ditemukan, coba baca ulang...")
        
        for row in reader:
            if not row or len(row) < 7:
                continue
            
            total_rows += 1
            
            # Ekstrak kolom
            jurusan     = row[2].strip() if len(row) > 2 else ""
            angkatan    = row[3].strip() if len(row) > 3 else ""
            hobi        = row[4].strip() if len(row) > 4 else ""
            waktu_luang = row[5].strip() if len(row) > 5 else ""
            ukm_ids_str = row[6].strip() if len(row) > 6 else ""
            tujuan      = row[7].strip() if len(row) > 7 else ""

            # Parse ID UKM
            ukm_ids = parse_ukm_ids(ukm_ids_str)
            
            if not ukm_ids:
                skipped_rows += 1
                continue

            # Preprocessing teks
            hobi_clean        = preprocess_text(hobi)
            waktu_luang_clean = preprocess_text(waktu_luang)
            tujuan_clean      = preprocess_text(tujuan)

            # Gabungkan semua sinyal teks
            # Bobot: hobi (2x) + waktu_luang (2x) + tujuan (1x)
            combined_text = f"{hobi_clean} {hobi_clean} {waktu_luang_clean} {waktu_luang_clean} {tujuan_clean}"
            combined_text = re.sub(r'\s+', ' ', combined_text).strip()

            if not combined_text:
                skipped_rows += 1
                continue

            valid_rows += 1
            for uid in ukm_ids:
                if uid in ukm_profiles:
                    ukm_profiles[uid]["texts"].append(combined_text)

    print(f"\n=== Statistik Data ===")
    print(f"Total baris dibaca : {total_rows}")
    print(f"Baris valid        : {valid_rows}")
    print(f"Baris dilewati     : {skipped_rows}")
    print(f"")
    print(f"{'UKM':<40} {'Responden':>10}")
    print("-" * 52)
    for uid, profile in ukm_profiles.items():
        print(f"{profile['name']:<40} {len(profile['texts']):>10}")

    # =========================================================================
    # Bangun output data JSON
    # =========================================================================
    output_data = []
    for u in ukm_list:
        uid     = u["id"]
        texts   = ukm_profiles[uid]["texts"]
        kw_data = ukm_keywords_data.get(str(uid), {})
        keywords= kw_data.get("keywords", [])
        desc    = kw_data.get("description", "")

        # NLP Profile: gabungan responden + keyword dictionary (untuk training TF-IDF)
        if texts:
            responden_text = " ".join(texts)
            # Tambahkan keyword (bobot 3x) untuk memperkuat sinyal tiap UKM
            keyword_boost  = " ".join(keywords * 3)
            nlp_profile    = f"{responden_text} {keyword_boost}"
        else:
            # Fallback: gunakan keyword saja bila tidak ada responden
            nlp_profile = " ".join(keywords * 5)

        output_data.append({
            "id"         : uid,
            "ukm_name"   : u["ukm_name"],
            "category"   : u["category"],
            "description": desc,
            "keywords"   : keywords,
            "nlp_profile": nlp_profile,
            "responden_count": len(texts)
        })

    # Simpan ke JSON
    json_path = os.path.join(base_dir, "data", "ukm_data.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(output_data, f, indent=4, ensure_ascii=False)

    print(f"\nData UKM berhasil diproses dan disimpan ke: {json_path}")
    return output_data


if __name__ == "__main__":
    process_data()
