import os
import io
import pandas as pd
from flask import Flask, render_template, request, jsonify, send_file

from ml_predict import get_predictor
from utils import preprocess_text

app = Flask(__name__)
app.config['MODEL_PATH'] = os.path.join(os.path.dirname(__file__), 'saved_model')

# Menyimpan hasil prediksi batch terakhir (in-memory, cukup untuk aplikasi sederhana)
LAST_RESULT = None


@app.route('/')
def index():
    """Landing page + tools (prediksi teks & upload CSV)"""
    return render_template('index.html')


@app.route('/api/predict', methods=['POST'])
def api_predict():
    """Prediksi sentimen untuk satu teks"""
    data = request.get_json(silent=True) or {}
    text = (data.get('text') or '').strip()

    if not text:
        return jsonify({'error': 'Teks tidak boleh kosong'}), 400

    try:
        predictor = get_predictor(app.config['MODEL_PATH'])
        clean_text = preprocess_text(text)
        result = predictor.predict(clean_text)
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/upload', methods=['POST'])
def api_upload():
    """Prediksi sentimen untuk banyak komentar sekaligus (upload CSV)"""
    global LAST_RESULT

    if 'file' not in request.files:
        return jsonify({'error': 'Tidak ada file yang diupload'}), 400

    file = request.files['file']

    if file.filename == '' or not file.filename.lower().endswith('.csv'):
        return jsonify({'error': 'File harus berformat .csv'}), 400

    try:
        df = pd.read_csv(file)

        # Gunakan kolom 'text' jika ada, jika tidak pakai kolom pertama
        text_col = 'text' if 'text' in df.columns else df.columns[0]
        df = df.dropna(subset=[text_col])

        predictor = get_predictor(app.config['MODEL_PATH'])

        labels, confidences = [], []
        for text in df[text_col].astype(str):
            clean_text = preprocess_text(text)
            result = predictor.predict(clean_text)
            labels.append(result['label'])
            confidences.append(result['confidence'])

        df['label'] = labels
        df['confidence'] = confidences

        summary = {
            'total': int(len(df)),
            'positif': int((df['label'] == 'Positif').sum()),
            'negatif': int((df['label'] == 'Negatif').sum()),
            'netral': int((df['label'] == 'Netral').sum()),
        }

        # Simpan file hasil ke memory untuk fitur download
        output = io.BytesIO()
        df.to_excel(output, index=False, engine='openpyxl')
        output.seek(0)
        LAST_RESULT = output

        preview = df.head(20)[[text_col, 'label', 'confidence']].rename(
            columns={text_col: 'text'}
        ).to_dict(orient='records')

        return jsonify({'success': True, **summary, 'preview': preview})

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/download')
def api_download():
    """Download hasil prediksi batch terakhir sebagai Excel"""
    if LAST_RESULT is None:
        return "Belum ada hasil prediksi untuk diunduh", 404

    LAST_RESULT.seek(0)
    return send_file(
        LAST_RESULT,
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        as_attachment=True,
        download_name='hasil_prediksi_sentimen.xlsx'
    )


if __name__ == '__main__':
    app.run(debug=True)
