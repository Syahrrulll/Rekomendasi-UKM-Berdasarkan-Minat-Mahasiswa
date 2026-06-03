import json
import os
from . import db
from .models import UkmProfile

def seed_data():
    # Hapus data lama agar tergantikan dengan data baru
    if UkmProfile.query.first():
        print("Menghapus data UKM lama dari database...")
        UkmProfile.query.delete()
        db.session.commit()

    basedir = os.path.abspath(os.path.dirname(__file__))
    data_path = os.path.join(basedir, '..', 'data', 'ukm_data.json')
    
    try:
        with open(data_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            
        for item in data:
            ukm = UkmProfile(
                ukm_name=item['ukm_name'],
                category=item['category'],
                description=item['description'],
                nlp_profile=item.get('nlp_profile', '')
            )
            db.session.add(ukm)
            
        db.session.commit()
        print(f"Berhasil melakukan seeding {len(data)} data UKM.")
    except Exception as e:
        print(f"Terjadi kesalahan saat seeding: {e}")
        db.session.rollback()
