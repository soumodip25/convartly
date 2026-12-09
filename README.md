# Convartly – Free PDF & Image Converter

**Convartly** is a lightweight, web-based file conversion application designed to make document and image conversion simple and accessible. It allows users to convert PDF documents, Word files, and images through a clean web interface without requiring manual command-line operations.

Built with Python and Flask, Convartly combines document-processing libraries with LibreOffice and Poppler to handle different conversion tasks.

---

## Features

### 1. PDF to Word
Convert PDF documents into editable Microsoft Word (`.docx`) files.

- Extract text and reconstruct paragraphs.
- Detect headings and basic text formatting.
- Extract and reconstruct tables.
- Include images from PDF pages.
- Support an alternative layout-preserving conversion mode.

### 2. Word to PDF
Convert Word and other supported office documents into PDF.

Supported input formats:
- `.doc`
- `.docx`
- `.odt`
- `.rtf`

Powered by LibreOffice in headless mode.

### 3. Images to PDF
Combine multiple images into a single PDF document.

Supported image formats:
- JPG / JPEG
- PNG
- BMP
- GIF
- TIFF
- WEBP

Each image is placed on a separate PDF page, making it useful for creating digital documents from photographs and scanned pages.

### 4. PDF to Images
Convert PDF pages into individual image files.

- Export pages as PNG or JPG.
- Configure image resolution (DPI).
- Automatically package multiple converted pages into a ZIP archive.
- Download a single image directly when the PDF contains only one page.

---

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.11+ | Core programming language |
| Flask | Web application and routing |
| HTML / CSS / JavaScript | Frontend interface |
| Pillow | Image processing |
| pdf2image | PDF page rendering |
| pdfplumber | PDF text and table extraction |
| python-docx | Word document generation |
| img2pdf | Image-to-PDF conversion |
| LibreOffice | Office document conversion |
| Poppler | PDF rendering support |
| Gunicorn | Production WSGI server |
| Docker | Containerization and deployment |

---

## Project Structure

```text
convartly/
│
├── app.py
│   └── Flask application, upload handling,
│       conversion routes and file downloads
│
├── converters.py
│   └── Core PDF, Word and image conversion logic
│
├── templates/
│   └── HTML templates for the web interface
│
├── requirements.txt
│   └── Python dependencies
│
├── Dockerfile
│   └── Docker configuration
│
├── .dockerignore
│
├── .gitignore
│
└── README.md
```

---

## How It Works

Convartly follows a simple file-processing workflow:

1. The user selects a conversion option from the web interface.
2. The file is uploaded to the Flask backend.
3. The application validates the conversion type and file extension.
4. The appropriate conversion function processes the uploaded file.
5. The generated file is returned as a downloadable attachment.
6. Temporary working files are automatically cleaned up.

### Conversion Workflow

```text
             User Interface
                   |
                   v
             Flask Backend
                   |
                   v
          File Validation
                   |
                   v
          Conversion Engine
                   |
        +----------+----------+
        |          |          |
        v          v          v
      PDF        Word       Images
        |          |          |
        +----------+----------+
                   |
                   v
             Output File
                   |
                   v
             File Download
```

---

## Installation and Setup

### Prerequisites

Make sure you have installed:

- Python 3.11 or later
- LibreOffice
- Poppler
- Git

LibreOffice and Poppler are required system dependencies and cannot be installed using `pip` alone.

### 1. Clone the Repository

```bash
git clone https://github.com/soumodip25/convartly.git
```

### 2. Navigate to the Project Directory

```bash
cd convartly
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it:

**Windows:**
```bash
venv\Scripts\activate
```

**Linux / macOS:**
```bash
source venv/bin/activate
```

### 4. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 5. Install System Dependencies

**Ubuntu / Debian:**

```bash
sudo apt update
sudo apt install libreoffice-writer libreoffice-draw poppler-utils
```

**Windows:**

Install LibreOffice and Poppler separately, then make sure their executable directories are available through the system PATH.

### 6. Run the Application

```bash
python app.py
```

Open the following address in your browser:

```text
http://localhost:5000
```

---

## Docker Deployment

Convartly includes a Dockerfile with Python, LibreOffice, Poppler and the required application dependencies.

Build the Docker image:

```bash
docker build -t convartly .
```

Run the container:

```bash
docker run -p 5000:5000 convartly
```

Access the application:

```text
http://localhost:5000
```

---

## Conversion Modes

| Mode | Input | Output |
|---|---|---|
| PDF to Word | PDF | DOCX |
| Word to PDF | DOC, DOCX, ODT, RTF | PDF |
| Images to PDF | Multiple images | PDF |
| PDF to Images | PDF | PNG, JPG or ZIP |

---

## Current Limitations

- Scanned PDFs do not currently have a dedicated OCR processing engine.
- Complex PDF layouts may not be reproduced perfectly in Word documents.
- Font availability can affect document appearance.
- Conversion performance depends on document size, page count and available system resources.
- PDF-to-Word conversion is based on document reconstruction and may require manual formatting adjustments.

---

## Future Development

Potential improvements planned for future versions:

- PDF to Excel conversion.
- PDF to TXT conversion.
- OCR support for scanned documents.
- PDF merging and splitting.
- PDF compression.
- Improved document layout reconstruction.
- Better batch-processing support.
- Enhanced file validation and error handling.
- User accounts and conversion history.

---

## Contributing

Contributions, suggestions and bug reports are welcome.

If you want to contribute:

1. Fork this repository.
2. Create a new branch.
3. Make your changes.
4. Test your implementation.
5. Submit a pull request.

---

## Author

**Soumodip Karan**

- GitHub: [@soumodip25](https://github.com/soumodip25)

---

## License

No license has currently been specified for this repository. A license can be added to clarify how others may use, modify and distribute the project.

---

**Convartly – Making document conversion simple.**