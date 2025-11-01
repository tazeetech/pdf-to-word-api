"""
PDF to Word Converter - Flask Backend
Converts PDF files to Word (.docx) using pdf2docx.
"""

import os
import logging
import tempfile
import shutil
from flask import Flask, request, jsonify, send_file, render_template
from werkzeug.utils import secure_filename
from typing import Tuple
from datetime import datetime
import uuid

from pdf2docx import Converter

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('app.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Configuration
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['OUTPUT_FOLDER'] = 'outputs'

# Allowed file extensions
ALLOWED_EXTENSIONS = {'pdf'}

# Ensure directories exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['OUTPUT_FOLDER'], exist_ok=True)


def allowed_file(filename: str) -> bool:
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def convert_pdf_to_docx(input_path: str, output_dir: str) -> Tuple[bool, str]:
    """
    Convert a PDF file to DOCX using pdf2docx.
    Returns (success, output_path_or_error).
    """
    try:
        base_name = os.path.splitext(os.path.basename(input_path))[0]
        docx_path = os.path.join(output_dir, f"{base_name}.docx")

        logger.info(f"Starting PDF->DOCX conversion: {input_path}")
        converter = Converter(input_path)
        try:
            # start=0, end=None converts all pages
            converter.convert(docx_path, start=0, end=None)
        finally:
            converter.close()

        if os.path.exists(docx_path) and os.path.getsize(docx_path) > 0:
            logger.info(f"DOCX generated: {docx_path}")
            return True, docx_path

        return False, "DOCX file not generated"

    except Exception as e:
        logger.error(f"Conversion error: {str(e)}")
        return False, f"Conversion error: {str(e)}"


@app.route('/', methods=['GET'])
def home():
    return render_template('index.html')


@app.route('/health', methods=['GET'])
def health():
    return jsonify({
        'status': 'OK',
        'service': 'PDF to Word Converter',
        'timestamp': datetime.utcnow().isoformat()
    })


@app.route('/convert', methods=['POST'])
def convert_file():
    try:
        if 'file' not in request.files:
            logger.warning("No file uploaded")
            return jsonify({'error': 'No file uploaded'}), 400

        file = request.files['file']
        if file.filename == '':
            logger.warning("No file selected")
            return jsonify({'error': 'No file selected'}), 400

        if not allowed_file(file.filename):
            logger.warning(f"Invalid file type: {file.filename}")
            return jsonify({'error': 'Invalid file type. Only .pdf files are allowed.'}), 400

        filename = secure_filename(file.filename)
        unique_id = str(uuid.uuid4())[:8]
        filename = f"{unique_id}_{filename}"

        upload_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(upload_path)
        logger.info(f"File uploaded to {upload_path}")

        temp_output_dir = tempfile.mkdtemp()
        try:
            success, result = convert_pdf_to_docx(upload_path, temp_output_dir)
            if success:
                docx_path = result
                output_filename = os.path.basename(docx_path)
                return send_file(
                    docx_path,
                    as_attachment=True,
                    download_name=output_filename,
                    mimetype='application/vnd.openxmlformats-officedocument.wordprocessingml.document'
                )
            else:
                logger.error(f"Conversion failed: {result}")
                return jsonify({'error': result}), 500
        finally:
            try:
                if os.path.exists(upload_path):
                    os.remove(upload_path)
            except Exception as e:
                logger.error(f"Cleanup upload error: {str(e)}")
            try:
                if os.path.exists(temp_output_dir):
                    shutil.rmtree(temp_output_dir)
            except Exception as e:
                logger.error(f"Cleanup temp dir error: {str(e)}")

    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        return jsonify({'error': 'An unexpected error occurred. Please try again.'}), 500


@app.route('/info', methods=['GET'])
def info():
    return jsonify({
        'service': 'PDF to Word Converter',
        'version': '1.0.0',
        'supported_formats': list(ALLOWED_EXTENSIONS),
        'max_file_size_mb': app.config['MAX_CONTENT_LENGTH'] // (1024 * 1024),
        'endpoints': {
            'convert': 'POST /convert - Upload PDF file for conversion',
            'health': 'GET /health - Health check',
            'info': 'GET /info - Service information'
        }
    })


@app.errorhandler(413)
def too_large(e):
    return jsonify({'error': 'File too large. Maximum size is 50MB.'}), 413


@app.errorhandler(404)
def not_found(e):
    return jsonify({'error': 'Endpoint not found'}), 404


@app.errorhandler(500)
def internal_error(e):
    logger.error(f"Internal server error: {str(e)}")
    return jsonify({'error': 'Internal server error. Please try again.'}), 500


if __name__ == '__main__':
    logger.info("Starting PDF to Word Converter service")
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)






