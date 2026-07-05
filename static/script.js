// ===== Prediksi Satu Teks =====
document.getElementById('btnPredict').addEventListener('click', async () => {
    const text = document.getElementById('textInput').value.trim();
    if (!text) {
        alert('Masukkan teks terlebih dahulu');
        return;
    }

    try {
        const response = await fetch('/api/predict', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ text })
        });
        const data = await response.json();

        if (response.ok) {
            document.getElementById('resText').textContent = text;
            document.getElementById('resLabel').textContent = data.label;
            document.getElementById('resConfidence').textContent = (data.confidence * 100).toFixed(2) + '%';

            const badge = document.getElementById('resLabel');
            badge.className = 'badge';
            if (data.label === 'Positif') badge.classList.add('bg-success');
            else if (data.label === 'Negatif') badge.classList.add('bg-danger');
            else badge.classList.add('bg-warning', 'text-dark');

            document.getElementById('textResult').classList.remove('d-none');
        } else {
            alert('Error: ' + data.error);
        }
    } catch (err) {
        alert('Error: ' + err.message);
    }
});

// ===== Upload CSV =====
const uploadBox = document.getElementById('uploadBox');
const csvFile = document.getElementById('csvFile');
const progressWrap = document.getElementById('progressWrap');
const uploadProgress = document.getElementById('uploadProgress');
const uploadStatus = document.getElementById('uploadStatus');
const batchResult = document.getElementById('batchResult');

uploadBox.addEventListener('click', () => csvFile.click());

uploadBox.addEventListener('dragover', (e) => {
    e.preventDefault();
    uploadBox.classList.add('dragover');
});

uploadBox.addEventListener('dragleave', () => uploadBox.classList.remove('dragover'));

uploadBox.addEventListener('drop', (e) => {
    e.preventDefault();
    uploadBox.classList.remove('dragover');
    if (e.dataTransfer.files.length > 0) {
        csvFile.files = e.dataTransfer.files;
        handleUpload();
    }
});

csvFile.addEventListener('change', handleUpload);

function handleUpload() {
    const file = csvFile.files[0];
    if (!file) return;

    const formData = new FormData();
    formData.append('file', file);

    progressWrap.classList.remove('d-none');
    batchResult.classList.add('d-none');
    uploadProgress.style.width = '10%';
    uploadStatus.textContent = 'Mengupload & memproses file...';

    const xhr = new XMLHttpRequest();

    xhr.upload.addEventListener('progress', (e) => {
        if (e.lengthComputable) {
            const pct = Math.min(30, (e.loaded / e.total) * 30);
            uploadProgress.style.width = pct + '%';
        }
    });

    xhr.addEventListener('load', () => {
        uploadProgress.style.width = '100%';

        if (xhr.status === 200) {
            const data = JSON.parse(xhr.responseText);
            if (data.success) {
                uploadStatus.textContent = 'Selesai!';

                document.getElementById('sumTotal').textContent = data.total;
                document.getElementById('sumPositif').textContent = data.positif;
                document.getElementById('sumNegatif').textContent = data.negatif;
                document.getElementById('sumNetral').textContent = data.netral;

                const tbody = document.getElementById('previewBody');
                tbody.innerHTML = '';
                data.preview.forEach(row => {
                    let badgeClass = 'bg-warning text-dark';
                    if (row.label === 'Positif') badgeClass = 'bg-success';
                    if (row.label === 'Negatif') badgeClass = 'bg-danger';

                    tbody.innerHTML += `
                        <tr>
                            <td>${row.text}</td>
                            <td><span class="badge ${badgeClass}">${row.label}</span></td>
                            <td>${(row.confidence * 100).toFixed(2)}%</td>
                        </tr>
                    `;
                });

                batchResult.classList.remove('d-none');
                progressWrap.classList.add('d-none');
                csvFile.value = '';
            } else {
                uploadStatus.textContent = 'Error: ' + data.error;
            }
        } else {
            uploadStatus.textContent = 'Upload gagal';
        }
    });

    xhr.addEventListener('error', () => {
        uploadStatus.textContent = 'Terjadi kesalahan saat upload';
    });

    xhr.open('POST', '/api/upload');
    xhr.send(formData);
}
