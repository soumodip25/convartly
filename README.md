<div align="center">

# Convartly

**High-Performance Web-Based File & Document Conversion Engine**

[![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](LICENSE)
[![PRs Welcome](https://img.shields.io/badge/PRs-Welcome-brightgreen?style=for-the-badge)](https://github.com/soumodip25/convartly/pulls)
[![Maintenance](https://img.shields.io/badge/Maintained-Yes-blue?style=for-the-badge)](https://github.com/soumodip25/convartly)

*A modular, lightweight web application engineered for rapid document transformation, PDF manipulation, and secure, stateless file processing.*

</div>

---

## Table of Contents

1. [Overview](#overview)
2. [Core Capabilities](#core-capabilities)
3. [Internal Architecture & Mechanism](#internal-architecture--mechanism)
4. [Technology Stack](#technology-stack)
5. [Directory Structure](#directory-structure)
6. [Quick Start & Installation](#quick-start--installation)
7. [Usage Guide](#usage-guide)
8. [Contributing](#contributing)
9. [License & Author](#license--author)

---

## Overview

**Convartly** eliminates the friction of desktop software and bloated online converters by providing a clean, browser-based interface for everyday file operations. Built around a modular Python backend, it processes documents, spreadsheets, and images reliably while enforcing strict temporary file cleanup to protect user privacy.

---

## Core Capabilities

| Category | Supported Operations |
| :--- | :--- |
| **Document Conversion** | PDF $\leftrightarrow$ DOCX, TXT $\rightarrow$ PDF |
| **PDF Manipulation** | Multi-file Merging, Page Splitting, File Compression |
| **Image Processing** | Format Conversion (`PNG`, `JPG`, `WEBP`), Image-to-PDF |
| **Security & Privacy** | Sanitized file handling, automated post-download purging |

---

## Internal Architecture & Mechanism

Convartly follows a four-stage **Upload $\rightarrow$ Validate $\rightarrow$ Transform $\rightarrow$ Purge** pipeline to keep memory usage low and prevent leftover user data on disk.

### Request Lifecycle

1. **Client-Side Ingestion:**
   The user selects or drops a file into the browser interface. Client-side scripts validate basic file extensions and display upload progress before dispatching an asynchronous `multipart/form-data` HTTP `POST` request to the server.
2. **Security & MIME Validation:**
   The backend intercepts the payload, sanitizes the original filename via `Werkzeug` to prevent directory traversal attacks, and verifies both the file extension and MIME header before assigning a unique session UUID.
3. **Engine Dispatch & Transformation:**
   Based on the requested target format, the router delegates the file to an isolated conversion module:
   * **PDF Operations:** Handled via `PyMuPDF` (`fitz`) and `pypdf` for low-level page tree manipulation, stream compression, and merging.
   * **Office Documents:** Processed using `pdf2docx` and `python-docx` to preserve layout structure, tables, and typography during cross-format conversion.
   * **Raster Graphics:** Decoded and re-encoded through `Pillow` (`PIL`) with configurable quality and DPI settings.
4. **Delivery & Automated Cleanup:**
   Once the output artifact is written, the server streams the binary file back to the client with `Content-Disposition: attachment` headers. A background cleanup hook then removes both the raw input and generated output from temporary storage.

---

## Technology Stack

* **Frontend:** HTML5, CSS3, Vanilla JavaScript (Fetch API, Drag-and-Drop API)
* **Backend Framework:** Python 3.9+ (Flask / FastAPI)
* **Core Processing Engines:**
  * `PyMuPDF` (`fitz`) & `pypdf` — PDF rendering, splitting, merging, and compression
  * `pdf2docx` & `python-docx` — Document parsing and DOCX generation
  * `Pillow` (`PIL`) — Image format transcoding and optimization
  * `Werkzeug` — Secure filename sanitization and WSGI utilities

---

## Directory Structure

```text
convartly/
├── app.py                  # Application entry point, routing, and lifecycle hooks
├── converters/             # Isolated conversion modules
│   ├── pdf_engine.py       # Merge, split, and compress logic
│   ├── doc_engine.py       # PDF <-> DOCX conversion handlers
│   └── img_engine.py       # Image transcoding and optimization
├── static/                 # Frontend assets
│   ├── css/                # Stylesheets and responsive layouts
│   └── js/                 # Drag-and-drop and async upload handlers
├── templates/              # Jinja2 HTML views
├── uploads/                # Ephemeral workspace (auto-cleaned)
├── requirements.txt        # Pinned Python dependencies
└── README.md               # Project documentation