// PDF to Word Converter - Frontend JavaScript

let selectedFile = null;
let convertedFileUrl = null;

document.addEventListener('DOMContentLoaded', function() {
    const fileInput = document.getElementById('fileInput');
    const uploadArea = document.getElementById('uploadArea');

    if (fileInput) {
        fileInput.addEventListener('change', handleFileSelect);
        uploadArea.addEventListener('dragover', handleDragOver);
        uploadArea.addEventListener('dragleave', handleDragLeave);
        uploadArea.addEventListener('drop', handleDrop);
    }

    const convertBtn = document.getElementById('convertBtn');
    if (convertBtn) {
        convertBtn.addEventListener('click', convertFile);
    }
});

function handleFileSelect(event) {
    const file = event.target.files[0];
    processFile(file);
}

function handleDragOver(event) {
    event.preventDefault();
    event.stopPropagation();
    document.getElementById('uploadArea').classList.add('dragover');
}

function handleDragLeave(event) {
    event.preventDefault();
    event.stopPropagation();
    document.getElementById('uploadArea').classList.remove('dragover');
}

function handleDrop(event) {
    event.preventDefault();
    event.stopPropagation();
    document.getElementById('uploadArea').classList.remove('dragover');
    const file = event.dataTransfer.files[0];
    if (file && file.type === 'application/pdf') {
        document.getElementById('fileInput').files = event.dataTransfer.files;
        processFile(file);
    } else {
        showError('Please select a valid PDF file.');
    }
}

function processFile(file) {
    if (!file) return;
    if (file.type !== 'application/pdf') {
        showError('Please select a valid PDF file.');
        return;
    }
    if (file.size > 50 * 1024 * 1024) {
        showError('File size exceeds 50MB limit.');
        return;
    }
    selectedFile = file;
    showFileInfo(file);
    document.getElementById('convertBtn').disabled = false;
    hideMessages();
}

function showFileInfo(file) {
    document.getElementById('fileName').textContent = file.name;
    document.getElementById('fileSize').textContent = formatFileSize(file.size);
    document.getElementById('fileInfo').classList.remove('d-none');
}

function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

function convertFile() {
    if (!selectedFile) {
        showError('Please select a PDF file first.');
        return;
    }
    showProgress();
    const formData = new FormData();
    formData.append('file', selectedFile);
    fetch('/convert', {
        method: 'POST',
        body: formData
    })
    .then(response => {
        if (response.ok) {
            return response.blob();
        } else {
            return response.json().then(data => { throw new Error(data.error || 'Conversion failed'); });
        }
    })
    .then(blob => {
        const url = window.URL.createObjectURL(blob);
        convertedFileUrl = url;
        const downloadBtn = document.getElementById('downloadBtn');
        const fileName = selectedFile.name.replace(/\.pdf$/i, '.docx');
        downloadBtn.href = url;
        downloadBtn.download = fileName;
        showSuccess();
        if (window.oldBlobUrl) {
            window.URL.revokeObjectURL(window.oldBlobUrl);
        }
        window.oldBlobUrl = url;
    })
    .catch(error => {
        showError(error.message || 'An error occurred during conversion.');
    });
}

function showProgress() {
    document.getElementById('convertBtn').disabled = true;
    document.getElementById('progressSection').classList.remove('d-none');
    document.getElementById('successMessage').classList.add('d-none');
    document.getElementById('errorMessage').classList.add('d-none');
}

function showSuccess() {
    document.getElementById('progressSection').classList.add('d-none');
    document.getElementById('successMessage').classList.remove('d-none');
    document.getElementById('errorMessage').classList.add('d-none');
    document.getElementById('convertBtn').disabled = false;
}

function showError(message) {
    document.getElementById('progressSection').classList.add('d-none');
    document.getElementById('successMessage').classList.add('d-none');
    document.getElementById('errorMessage').classList.remove('d-none');
    document.getElementById('errorText').textContent = message;
    document.getElementById('convertBtn').disabled = false;
}

function hideMessages() {
    document.getElementById('progressSection').classList.add('d-none');
    document.getElementById('successMessage').classList.add('d-none');
    document.getElementById('errorMessage').classList.add('d-none');
}

window.clearFile = function() {
    selectedFile = null;
    convertedFileUrl = null;
    document.getElementById('fileInput').value = '';
    document.getElementById('fileInfo').classList.add('d-none');
    document.getElementById('convertBtn').disabled = true;
    hideMessages();
};






