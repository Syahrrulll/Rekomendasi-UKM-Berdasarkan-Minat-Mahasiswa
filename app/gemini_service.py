import google.generativeai as genai
import json
import os
from dotenv import load_dotenv

load_dotenv()

# Setup API Key dari .env
API_KEY = os.environ.get("GEMINI_API_KEY")
genai.configure(api_key=API_KEY)

# Konfigurasi model Gemini
generation_config = {
  "temperature": 0.7,
  "top_p": 0.95,
  "top_k": 40,
  "max_output_tokens": 4096,
}

model = genai.GenerativeModel(
    model_name="gemini-2.5-flash",
    generation_config=generation_config,
)

def build_system_prompt(ukm_data, user_input):
    """
    Membangun system prompt berdasarkan hasil rekomendasi UKM.
    Ini memastikan jawaban AI sangat relevan dengan hasil NLP.
    """
    ukm_list_text = ""
    for idx, ukm in enumerate(ukm_data):
        ukm_list_text += f"{idx+1}. {ukm['ukm_name']} (Kategori: {ukm['category']})\nDeskripsi: {ukm['description']}\n\n"
        
    prompt = f"""Kamu adalah 'UHO AI-Recommend', asisten virtual cerdas di Universitas Halu Oleo.
Tugas utamamu adalah membantu mahasiswa mendapatkan informasi lebih lanjut tentang Unit Kegiatan Mahasiswa (UKM) yang baru saja direkomendasikan kepadanya.

Konteks Mahasiswa:
Jurusan/Angkatan/Minat: {user_input}

Berdasarkan analisis sistem (NLP), mahasiswa ini telah direkomendasikan 3 UKM berikut:
{ukm_list_text}

Instruksi:
1. Jawab pertanyaan mahasiswa dengan sangat ramah, santai tapi sopan (menggunakan Bahasa Indonesia).
2. Fokuskan jawabanmu HANYA pada UKM-UKM yang direkomendasikan di atas. Jika ditanya info detail soal UKM tersebut (kegiatan, manfaat), kembangkan dari deskripsi yang ada dan pengetahuan umummu yang relevan.
3. Berikan jawaban yang ringkas dan mudah dibaca (gunakan bullet points jika perlu).
4. Jangan menjawab pertanyaan di luar konteks perkuliahan atau UKM.
"""
    return prompt

def generate_chat_response(user_message, ukm_data, user_input, chat_history=None):
    """
    Meminta jawaban dari Gemini berdasarkan riwayat dan konteks.
    """
    try:
        system_prompt = build_system_prompt(ukm_data, user_input)
        
        # Mulai sesi chat baru dengan instruksi sistem (simulasi dengan menggabungkan prompt pertama)
        # Karena Gemini API Python memiliki fitur chat, kita bisa menggunakan itu
        chat = model.start_chat(history=[])
        
        # Untuk injeksi sistem prompt, kita kirimkan sebagai pesan pertama dari 'user' secara rahasia
        hidden_context = f"[SYSTEM INSTRUCTION: {system_prompt}]\n\nPertanyaan pengguna: {user_message}"
        
        response = chat.send_message(hidden_context)
        return {"status": "success", "reply": response.text}
        
    except Exception as e:
        # Menampilkan pesan error asli agar developer tahu jika API Key bermasalah (misal: suspended)
        print(f"Gemini Error: {str(e)}")
        return {"status": "error", "message": f"Sistem AI: {str(e)}"}
