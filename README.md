
<div align="center">

# Convartly

**Fast, Secure, Web-Based File & Document Conversion Platform**

[![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](LICENSE)
[![PRs Welcome](https://img.shields.io/badge/PRs-Welcome-brightgreen?style=for-the-badge)](https://github.com/soumodip25/convartly/pulls)
[![Maintained](https://img.shields.io/badge/Maintained-Yes-blue?style=for-the-badge)](https://github.com/soumodip25/convartly)

*Developed by **[Soumodip Karan](https://github.com/soumodip25)** — A modular Python web engine built for seamless document transformation, PDF manipulation, and privacy-first file processing.*

</div>

---

## Table of Contents

1. [About the Project](#about-the-project)
2. [Creator & Developer Info](#creator--developer-info)
3. [Key Features & Supported Formats](#key-features--supported-formats)
4. [How Everything Works (Internal Mechanism)](#how-everything-works-internal-mechanism)
5. [Technology Stack & Libraries](#technology-stack--libraries)
6. [Project Structure](#project-structure)
7. [Complete Computer Setup Guide](#complete-computer-setup-guide)
8. [How to Use Convartly](#how-to-use-convartly)
9. [Troubleshooting Common Setup Issues](#troubleshooting-common-setup-issues)
10. [Contributing](#contributing)
11. [License](#license)

---

## About the Project

**Convartly** is a lightweight, browser-based file conversion platform designed to eliminate the need for heavy desktop software or ad-cluttered online tools. Users can upload documents, PDFs, or images directly from their computer or mobile browser, convert them into their desired format within seconds, and download the result immediately—without leaving leftover files stored on the server.

---

## Creator & Developer Info

* **Creator & Lead Developer:** Soumodip Karan
* **Role:** Full-Stack Web & Python Developer
* **Education:** Master of Computer Applications (MCA), Department of Computer Science, Vidyasagar University
* **GitHub Profile:** [@soumodip25](https://github.com/soumodip25)
* **Project Repository:** [github.com/soumodip25/convartly](https://github.com/soumodip25/convartly)

---

## Key Features & Supported Formats

| Tool Category | Supported Conversions & Actions |
| :--- | :--- |
| **Document Conversion** | PDF $\rightarrow$ Word (`.docx`), Word (`.docx`) $\rightarrow$ PDF, Text (`.txt`) $\rightarrow$ PDF |
| **PDF Utilities** | Merge multiple PDFs into one, Split PDF pages, Compress large PDFs |
| **Image Conversion** | Convert between `PNG`, `JPG/JPEG`, and `WEBP`; Convert Images $\rightarrow$ PDF |
| **User Experience** | Drag-and-drop file upload, instant progress feedback, mobile-friendly responsive design |
| **Privacy & Security** | Secure filename sanitization, isolated session IDs, automatic temporary file deletion |

---

## How Everything Works (Internal Mechanism)

Convartly processes every file through a clean **4-Stage Pipeline**:

```text
[ 1. Browser Upload ] ──► [ 2. Security Check ] ──► [ 3. Python Conversion Engine ] ──► [ 4. Download & Auto-Purge ]

```

### Stage 1: Frontend Ingestion (Browser)

* When you drop or select a file, JavaScript checks the file extension and size on the client side before sending it.
* The file is transmitted asynchronously via an HTTP `POST` request (`multipart/form-data`) to the Python backend.

### Stage 2: Security & Validation (Server)

* The backend receives the file and sanitizes the filename using `Werkzeug` (`secure_filename`) to block malicious path characters.
* It verifies the actual file header/MIME type so renamed or corrupted files cannot crash the converter.
* Each request is assigned a unique temporary ID inside the `uploads/` workspace so multiple users never overwrite each other's files.

### Stage 3: Engine Dispatch & Conversion

The server routes the validated file to the dedicated Python processing library:

* **PDF Operations (`PyMuPDF` / `pypdf`):** Reads the PDF page tree, merges document streams, extracts specific page ranges, or re-compresses embedded images and streams to reduce file size.
* **PDF $\leftrightarrow$ DOCX (`pdf2docx` / `python-docx`):** Parses paragraphs, tables, margins, and fonts from PDFs to rebuild editable Word documents, or renders structured DOCX content into clean PDF pages.
* **Image Processing (`Pillow`):** Decodes raster images into pixel buffers, converts color modes (e.g., `RGBA` transparency to `RGB` for JPEG), and saves optimized output files.

### Stage 4: Delivery & Automatic Cleanup

* Once conversion finishes, the server streams the new file back to your browser to trigger an immediate download.
* After the response completes, an automated cleanup routine deletes both the uploaded source file and the converted output file from the server disk.

---

## Technology Stack & Libraries

* **Frontend:** HTML5, CSS3, Vanilla JavaScript (Fetch API, Drag-and-Drop API)
* **Backend:** Python 3.9+ (Flask / FastAPI)
* **Python Libraries Used:**
* `PyMuPDF` (`fitz`) & `pypdf` — Fast PDF rendering, merging, splitting, and compression
* `pdf2docx` & `python-docx` — Accurate PDF-to-Word and Word-to-PDF conversion
* `Pillow` (`PIL`) — Image format conversion (`PNG`, `JPG`, `WEBP`) and compression
* `Werkzeug` — Secure file upload handling and WSGI routing utilities



---

## Project Structure

```text
convartly/
├── app.py                  # Main server entry point, routes, and cleanup hooks
├── converters/             # Modular conversion scripts
│   ├── pdf_engine.py       # PDF merge, split, and compression functions
│   ├── doc_engine.py       # PDF <-> DOCX conversion logic
│   └── img_engine.py       # Image transcoding and optimization
├── static/                 # Static frontend files
│   ├── css/                # Responsive stylesheets
│   └── js/                 # Drag-and-drop and upload progress scripts
├── templates/              # HTML UI templates
├── uploads/                # Temporary workspace (auto-cleared after download)
├── requirements.txt        # List of required Python packages
└── README.md               # Full project documentation

```

---

## Complete Computer Setup Guide

Follow these exact steps to download and run **Convartly** on your own Windows, macOS, or Linux computer.

### Step 1: Check Prerequisites

Make sure you have **Python (version 3.9 or higher)** and **Git** installed on your computer. Verify by opening your terminal/command prompt and running:

```bash
python --version
git --version

```

*(If Python is not installed, download it from [python.org](https://www.python.org/downloads/) and check **"Add Python to PATH"** during installation.)*

---

### Step 2: Download (Clone) the Project

Open your terminal (or VS Code Terminal) and run:

```bash
git clone [https://github.com/soumodip25/convartly.git](https://github.com/soumodip25/convartly.git)
cd convartly

```

---

### Step 3: Create & Activate a Virtual Environment

Creating a virtual environment keeps project libraries isolated from your system Python.

* **On Windows (Command Prompt or PowerShell):**
```bash
python -m venv venv
venv\Scripts\activate

```


* **On macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate

```



*(You will see `(venv)` appear at the start of your terminal line once activated.)*

---

### Step 4: Install All Required Libraries

With `(venv)` active, install the dependencies listed in `requirements.txt`:

```bash
pip install --upgrade pip
pip install -r requirements.txt

```

---

### Step 5: Run the Application

Start the local web server:

```bash
python app.py

```

---

### Step 6: Open in Your Browser

Once the terminal shows the server is running (typically on port `5000`), open any web browser (Chrome, Edge, Firefox) and go to:

```text
[http://127.0.0.1:5000](http://127.0.0.1:5000)

```

---

## How to Use Convartly

1. **Choose a Conversion Tool:** On the home page, select the conversion type you need (e.g., *PDF to Word*, *Merge PDF*, *Image Converter*).
2. **Upload Your File(s):** Drag and drop your file into the upload box, or click **Select File** to browse your computer.
3. **Start Conversion:** Click the **Convert** button and wait a moment while the Python engine processes your file.
4. **Download:** Your converted file will download automatically to your computer's `Downloads` folder.

---

## Troubleshooting Common Setup Issues

* **`python` is not recognized (Windows):** Reinstall Python and make sure **"Add python.exe to PATH"** is checked, or try using `py app.py` instead of `python app.py`.
* **`No module named ...` error:** Ensure your virtual environment is activated (`(venv)` is visible in your terminal) before running `pip install -r requirements.txt`.
* **Port 5000 already in use:** Close any other local servers running on port 5000, or change the port number inside `app.py` (e.g., `app.run(port=5001)`).

---

## Contributing

Contributions, bug reports, and feature requests are welcome! Anyone can contribute to improving **Convartly**:

1. **Fork this repository** by clicking **Fork** at the top right of the GitHub page.
2. **Clone your fork** to your computer:
```bash
git clone [https://github.com/](https://github.com/)<your-username>/convartly.git
cd convartly

```


3. **Create a new branch** for your work:
```bash
git checkout -b feature/your-feature-name

```


4. **Make your changes** and test them locally on your machine.
5. **Commit and push** your code:
```bash
git add .
git commit -m "feat: add new conversion feature"
git push origin feature/your-feature-name

```


6. Open a **Pull Request** on [github.com/soumodip25/convartly/pulls](https://www.google.com/url?sa=E&source=gmail&q=https://github.com/soumodip25/convartly/pulls) explaining what you added or fixed.

---

## License

This project is open-source and licensed under the **MIT License**. See the [`LICENSE`](https://www.google.com/search?q=LICENSE) file for details.

---