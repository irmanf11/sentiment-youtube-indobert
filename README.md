# Analisis Sentimen Komentar YouTube - IndoBERT

Aplikasi web sederhana tanpa login/database. Fitur:

- Prediksi sentimen 1 teks
- Prediksi sentimen massal via upload CSV
- Download hasil prediksi dalam format Excel

## Cara Menjalankan

1. Buat virtual environment & install dependencies:

   ```bash
   python -m venv venv
   venv\Scripts\activate      # Windows
   source venv/bin/activate   # Linux/Mac

   pip install -r requirements.txt
   ```

2. Letakkan folder model hasil fine-tuning IndoBERT (dari Google Colab)
   dengan nama `saved_model/` di root folder project ini.

3. Jalankan aplikasi:

   ```bash
   python app.py
   ```

4. Buka browser: http://127.0.0.1:5000

Tutorial lengkap (dari labeling dataset, fine-tuning model, sampai deploy
aplikasi ini) tersedia di blog:
https://www.irmanf.web.id/2026/07/analisis-sentimen-komentar-youtube.html
