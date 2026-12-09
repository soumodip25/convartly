# File Converter

PDF → Word, Word → PDF, Image → PDF (multiple images = multi-page PDF), PDF → Image (PNG/JPG, ZIP for multi-page).

## Run
    pip install -r requirements.txt
    # system deps: LibreOffice (soffice) and Poppler (pdftoppm)
    python app.py        # open http://localhost:5000

Notes: PDF → Word gives editable text/tables/images by default; "Exact layout" keeps positions using text boxes.
Scanned (image-only) PDFs fall back to the layout mode; real OCR would need Tesseract.
