import re


def preprocess_text(text):
    """Membersihkan teks komentar sebelum diprediksi"""
    text = str(text).lower()
    text = re.sub(r'http\S+', '', text)      # hapus URL
    text = re.sub(r'@\w+', '', text)         # hapus mention
    text = re.sub(r'#\w+', '', text)         # hapus hashtag
    text = re.sub(r'[^\w\s]', ' ', text)     # hapus tanda baca
    text = re.sub(r'\d+', '', text)          # hapus angka
    text = re.sub(r'\s+', ' ', text).strip() # hapus spasi ganda
    return text
