import csv
import json
import os

def process_data():
    ukm_list = [
        {"id": 1, "ukm_name": "UKM Kewirausahaan", "category": "Kewirausahaan"},
        {"id": 2, "ukm_name": "UKM Bahasa Asing", "category": "Pendidikan"},
        {"id": 3, "ukm_name": "UKM Penalaran", "category": "Pendidikan"},
        {"id": 4, "ukm_name": "UKM KSR PMI", "category": "Kesehatan & Sosial"},
        {"id": 5, "ukm_name": "UKM Seni", "category": "Seni & Budaya"},
        {"id": 6, "ukm_name": "UKM Selam", "category": "Olahraga & Alam"},
        {"id": 7, "ukm_name": "UKM SAR", "category": "Kemanusiaan"},
        {"id": 8, "ukm_name": "UKM Pramuka", "category": "Kepemudaan"},
        {"id": 9, "ukm_name": "UKM Pencak Silat UHO", "category": "Olahraga Beladiri"},
        {"id": 10, "ukm_name": "UKM Ketahanan Nasional", "category": "Kepemudaan"},
        {"id": 11, "ukm_name": "UKM Mahacala", "category": "Pencinta Alam"},
        {"id": 12, "ukm_name": "UKM Langkoe Diving Club (LDC)", "category": "Olahraga & Alam"},
        {"id": 13, "ukm_name": "UKM Marching Band", "category": "Seni & Budaya"},
        {"id": 14, "ukm_name": "UKM Jurnalistik", "category": "Jurnalistik"},
        {"id": 15, "ukm_name": "UKM Fotografi", "category": "Seni & Budaya"},
        {"id": 16, "ukm_name": "UKM Google Developer Student Clubs", "category": "Sains & Teknologi"},
    ]

    ukm_profiles = {u["id"]: {"name": u["ukm_name"], "texts": []} for u in ukm_list}
    base_dir = os.path.dirname(os.path.abspath(__file__))
    csv_path = os.path.join(base_dir, "data", "Minat_UKM_Jawaban.csv")
    
    with open(csv_path, mode="r", encoding="utf-8") as f:
        reader = csv.reader(f)
        header = next(reader)
        # Indeks kolom yang relevan: 
        # 4: Kegiatan disukai
        # 5: Kegiatan waktu luang
        # 6: ID UKM yang ingin diikuti
        # 7: Tujuan mengikuti UKM
        for row in reader:
            if len(row) < 8:
                continue
            
            jurusan = row[2].strip()
            angkatan = row[3].strip()
            hobi = row[4].strip()
            waktu_luang = row[5].strip()
            ukm_ids_str = row[6].strip()
            tujuan = row[7].strip()
            
            if not ukm_ids_str:
                continue
                
            ids_str_list = ukm_ids_str.split(',')
            for id_str in ids_str_list:
                try:
                    ukm_id = int(id_str.strip())
                    if ukm_id in ukm_profiles:
                        # Gabungkan teks termasuk jurusan dan angkatan
                        combined_text = f"Jurusan {jurusan} Angkatan {angkatan} {hobi} {waktu_luang} {tujuan}"
                        ukm_profiles[ukm_id]["texts"].append(combined_text)
                except ValueError:
                    pass

    output_data = []
    for u in ukm_list:
        uid = u["id"]
        texts = ukm_profiles[uid]["texts"]
        # Fallback deskripsi yang bersih untuk ditampilkan di UI (selalu gunakan ini untuk UI)
        clean_description = f"Wadah untuk pengembangan minat, bakat, dan pengalaman berorganisasi mahasiswa di bidang {u['ukm_name']}. Menyelenggarakan berbagai kegiatan yang bermanfaat, membangun relasi, serta meningkatkan soft skill kepemimpinan, kerja sama tim, dan kepribadian yang aktif untuk dunia kerja dan masyarakat."
        
        if texts:
            # Jika ada respons, gunakan gabungan respons sebagai profil NLP
            nlp_profile = " ".join(texts)
        else:
            nlp_profile = clean_description
            
        output_data.append({
            "id": uid,
            "ukm_name": u["ukm_name"],
            "category": u["category"],
            "description": clean_description,
            "nlp_profile": nlp_profile
        })

    json_path = os.path.join(base_dir, "data", "ukm_data.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(output_data, f, indent=4, ensure_ascii=False)

    print(f"Data UKM berhasil diproses dan disimpan ke {json_path}")

if __name__ == "__main__":
    process_data()
