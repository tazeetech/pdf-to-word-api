# PDF to Word Converter API (Toolverse)

A lightweight Flask service to convert PDF files to Word (.docx) using pdf2docx, matching the structure and UX of the working PDF to Excel API.

## Endpoints
- GET / - UI
- GET /health - Health check
- GET /info - Service info
- POST /convert - Upload PDF, returns DOCX

## Run locally
```bash
pip install -r requirements.txt
python app.py
```

Open http://localhost:5000

## Docker
```bash
docker build -t toolverse-pdf-to-word .
docker run -p 5000:5000 toolverse-pdf-to-word
```

Or with compose:
```bash
docker-compose up --build
```

## Notes
- Max upload size: 50MB
- Supported input: .pdf
- Output: .docx




