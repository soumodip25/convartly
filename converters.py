"""Core conversion functions. Each returns the path of the output file."""
import io, os, shutil, subprocess, tempfile, zipfile
from pathlib import Path

import img2pdf
from PIL import Image
from pdf2image import convert_from_path

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".gif", ".tif", ".tiff", ".webp"}


def _clean(stem):
    import re
    return re.sub(r"^\d+_", "", stem)


def _soffice(args, cwd):
    exe = shutil.which("soffice") or shutil.which("libreoffice")
    if not exe:
        raise RuntimeError("LibreOffice is required (install it and make sure 'soffice' is on PATH).")
    profile = tempfile.mkdtemp(prefix="lo_profile_")
    cmd = [exe, f"-env:UserInstallation=file://{profile}", "--headless", "--norestore", *args]
    try:
        subprocess.run(cmd, cwd=cwd, check=True, capture_output=True, timeout=180)
    finally:
        shutil.rmtree(profile, ignore_errors=True)


def word_to_pdf(src, out_dir):
    src, out_dir = Path(src), Path(out_dir)
    _soffice(["--convert-to", "pdf", "--outdir", str(out_dir), str(src)], out_dir)
    out = out_dir / (src.stem + ".pdf")
    if not out.exists():
        raise RuntimeError("Word to PDF conversion failed.")
    return out


def pdf_to_word(src, out_dir, keep_layout=False, lang="eng"):
    """Default: editable Word (flowing paragraphs, headings, tables, images).
    keep_layout=True (or scanned PDFs with no text): LibreOffice import, which preserves
    positions but places text in text boxes."""
    src, out_dir = Path(src), Path(out_dir)
    out = out_dir / (src.stem + ".docx")
    if not keep_layout:
        try:
            if _pdf_to_word_editable(src, out):
                return out
        except Exception:
            pass
    if not keep_layout and tesseract_available() and _is_scanned(src):
        # Image-only PDF: read it with OCR so the Word file has real, editable text
        return ocr_convert([src], out_dir, "docx", lang, out_name=_clean(src.stem))
    _soffice(["--infilter=writer_pdf_import", "--convert-to", "docx:MS Word 2007 XML",
              "--outdir", str(out_dir), str(src)], out_dir)
    if not out.exists() or out.stat().st_size == 0:
        raise RuntimeError("PDF to Word conversion failed.")
    return out


def _is_scanned(src):
    import pdfplumber
    with pdfplumber.open(src) as pdf:
        return not any((p.extract_text() or "").strip() for p in pdf.pages[:5])


def _pdf_to_word_editable(src, out):
    """Returns False if the PDF has no extractable text (e.g. scanned)."""
    import pdfplumber
    from docx import Document
    from docx.shared import Pt, Inches
    doc = Document()
    any_text = False
    with pdfplumber.open(src) as pdf:
        for pn, page in enumerate(pdf.pages):
            tables = page.find_tables()
            tboxes = [t.bbox for t in tables]
            inside = lambda b: any(b[0] >= t[0]-2 and b[2] <= t[2]+2 and b[1] >= t[1]-2 and b[3] <= t[3]+2 for t in tboxes)
            items = []  # (top, kind, payload)
            for ln in page.extract_text_lines(return_chars=True, strip=True):
                if inside((ln["x0"], ln["top"], ln["x1"], ln["bottom"])):
                    continue
                chars = ln["chars"]
                size = max(ch["size"] for ch in chars)
                bold = sum("bold" in ch["fontname"].lower() for ch in chars) > len(chars) / 2
                ital = sum(("italic" in ch["fontname"].lower() or "oblique" in ch["fontname"].lower()) for ch in chars) > len(chars) / 2
                items.append((ln["top"], "line", (ln["text"], size, bold, ital, ln["x0"], ln["bottom"])))
            for t in tables:
                items.append((t.bbox[1], "table", t.extract()))
            for im in page.images:
                items.append((im["top"], "image", (im["x0"], im["top"], im["x1"], im["bottom"])))
            items.sort(key=lambda x: x[0])
            from collections import Counter
            cnt = Counter()
            for i in items:
                if i[1] == "line":
                    cnt[round(i[2][1])] += len(i[2][0])
            body = cnt.most_common(1)[0][0] if cnt else 11
            prev_bottom, para = None, None
            for top, kind, p in items:
                if kind == "line":
                    any_text = True
                    text, size, bold, ital, x0, bottom = p
                    heading = size >= body * 1.25
                    gap_big = prev_bottom is not None and top - prev_bottom > body * 0.9
                    if para is None or heading or gap_big or para["heading"]:
                        para = {"p": doc.add_paragraph(), "heading": heading}
                        if heading:
                            para["p"].paragraph_format.space_before = Pt(6)
                        if x0 > page.width * 0.2 and not heading:
                            para["p"].paragraph_format.left_indent = Inches(min((x0 - 72) / 72, 3))
                    else:
                        para["p"].add_run(" ")
                    r = para["p"].add_run(text)
                    r.font.size = Pt(round(size))
                    r.bold = bold or heading
                    r.italic = ital
                    prev_bottom = bottom
                elif kind == "table":
                    any_text = True
                    rows = [[(c or "").replace("\n", " ") for c in row] for row in p if row]
                    if rows:
                        w = max(len(r) for r in rows)
                        tbl = doc.add_table(rows=len(rows), cols=w); tbl.style = "Table Grid"
                        for i, row in enumerate(rows):
                            for j, cell in enumerate(row):
                                tbl.cell(i, j).text = cell
                        doc.add_paragraph()
                    para = None; prev_bottom = None
                else:
                    try:
                        import io
                        x0, t0, x1, b0 = p
                        img = page.crop((max(x0, 0), max(t0, 0), min(x1, page.width), min(b0, page.height))).to_image(resolution=150).original
                        buf = io.BytesIO(); img.convert("RGB").save(buf, "PNG"); buf.seek(0)
                        doc.add_picture(buf, width=Inches(min((x1 - x0) / 72, 6)))
                    except Exception:
                        pass
                    para = None; prev_bottom = None
            if pn < len(pdf.pages) - 1:
                doc.add_page_break()
    if not any_text:
        return False
    doc.save(out)
    return True


def images_to_pdf(srcs, out_path):
    """Merge one or more images into a single PDF (one image per page)."""
    clean = []
    tmp = Path(tempfile.mkdtemp(prefix="img_"))
    try:
        for i, s in enumerate(srcs):
            im = Image.open(s)
            # img2pdf can't take alpha / palette / animated images directly -> normalise to RGB PNG
            if im.mode != "RGB" and im.mode != "L":
                im = im.convert("RGB")
            p = tmp / f"{i:04d}.png"
            im.save(p)
            clean.append(str(p))
        with open(out_path, "wb") as f:
            f.write(img2pdf.convert(clean))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return Path(out_path)


def pdf_to_images(src, out_dir, fmt="png", dpi=150):
    """Render each page; returns a single image for 1-page PDFs, otherwise a ZIP."""
    src, out_dir = Path(src), Path(out_dir)
    fmt = fmt.lower().replace("jpg", "jpeg")
    ext = "jpg" if fmt == "jpeg" else fmt
    pages = convert_from_path(str(src), dpi=dpi)
    files = []
    for i, page in enumerate(pages, 1):
        p = out_dir / f"{_clean(src.stem)}_page_{i}.{ext}"
        page.convert("RGB").save(p, fmt.upper(), **({"quality": 92} if fmt == "jpeg" else {}))
        files.append(p)
    if len(files) == 1:
        return files[0]
    z = out_dir / f"{_clean(src.stem)}_images.zip"
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
        for p in files:
            zf.write(p, p.name)
    return z


# ======================= OCR =======================
import re
OCR_DPI = 200
OCR_MAX_PAGES = int(os.environ.get("OCR_MAX_PAGES", "40"))
LANG_NAMES = {"eng": "English", "ben": "Bengali", "hin": "Hindi", "deu": "German", "fra": "French",
              "spa": "Spanish", "ita": "Italian", "por": "Portuguese", "rus": "Russian", "ara": "Arabic",
              "chi_sim": "Chinese (Simplified)", "chi_tra": "Chinese (Traditional)", "jpn": "Japanese",
              "kor": "Korean", "tam": "Tamil", "tel": "Telugu", "urd": "Urdu", "mar": "Marathi",
              "guj": "Gujarati", "pan": "Punjabi", "heb": "Hebrew", "ind": "Indonesian"}


def tesseract_available():
    return shutil.which("tesseract") is not None


def ocr_languages():
    if not tesseract_available():
        return []
    try:
        import pytesseract
        return sorted(l for l in pytesseract.get_languages(config="") if l != "osd")
    except Exception:
        return []


def _check_lang(lang):
    lang = (lang or "eng").strip()
    if not re.fullmatch(r"[A-Za-z_]+(\+[A-Za-z_]+)*", lang):
        raise ValueError("Invalid language.")
    avail = ocr_languages()
    for part in lang.split("+"):
        if part not in avail:
            raise ValueError(f"OCR language '{part}' is not installed. Installed: {', '.join(avail) or 'none'}.")
    return lang


def _iter_pages(srcs, dpi=OCR_DPI):
    """Yield PIL images, one per page, across PDFs and image files (in order)."""
    from PIL import ImageOps
    import pypdf
    total = 0
    for s in srcs:
        s = Path(s)
        if s.suffix.lower() == ".pdf":
            n = len(pypdf.PdfReader(str(s)).pages)
            total += n
            if total > OCR_MAX_PAGES:
                raise ValueError(f"Too many pages (limit {OCR_MAX_PAGES}).")
            for p in range(1, n + 1):
                yield convert_from_path(str(s), dpi=dpi, first_page=p, last_page=p)[0].convert("RGB")
        else:
            total += 1
            if total > OCR_MAX_PAGES:
                raise ValueError(f"Too many pages (limit {OCR_MAX_PAGES}).")
            yield ImageOps.exif_transpose(Image.open(s)).convert("RGB")


def _prep(img):
    from PIL import ImageOps
    return ImageOps.autocontrast(ImageOps.grayscale(img))


def _page_paragraphs(img, lang):
    """Return list of (text, is_heading) paragraphs using Tesseract layout data."""
    import pytesseract
    from pytesseract import Output
    d = pytesseract.image_to_data(_prep(img), lang=lang, output_type=Output.DICT)
    pars, order = {}, []
    for i, w in enumerate(d["text"]):
        if not w.strip() or float(d["conf"][i]) < 0:
            continue
        key = (d["block_num"][i], d["par_num"][i])
        if key not in pars:
            pars[key] = {"lines": {}, "h": []}
            order.append(key)
        pars[key]["lines"].setdefault(d["line_num"][i], []).append(w)
        pars[key]["h"].append(d["height"][i])
    if not order:
        return []
    allh = sorted(h for k in order for h in pars[k]["h"])
    med = allh[len(allh) // 2] or 1
    out = []
    for k in order:
        text = " ".join(" ".join(ws) for _, ws in sorted(pars[k]["lines"].items()))
        hs = sorted(pars[k]["h"])
        out.append((text, hs[len(hs) // 2] > med * 1.3 and len(text) < 120))
    return out


def ocr_convert(srcs, out_dir, fmt="pdf", lang="eng", out_name=None):
    """OCR PDFs/images -> 'pdf' (searchable), 'docx' (editable) or 'txt'."""
    if not tesseract_available():
        raise RuntimeError("Tesseract OCR is not installed on this machine.")
    import pytesseract
    lang = _check_lang(lang)
    fmt = fmt.lower()
    if fmt not in ("pdf", "docx", "txt"):
        raise ValueError("Output must be pdf, docx or txt.")
    out_dir = Path(out_dir)
    base = out_name or (_clean(Path(srcs[0]).stem) + "_ocr")
    out = out_dir / f"{base}.{fmt}"

    if fmt == "pdf":
        from pypdf import PdfWriter, PdfReader
        w = PdfWriter()
        for img in _iter_pages(srcs):
            data = pytesseract.image_to_pdf_or_hocr(_prep(img), lang=lang, extension="pdf")
            for pg in PdfReader(io.BytesIO(data)).pages:
                w.add_page(pg)
        with open(out, "wb") as f:
            w.write(f)
    elif fmt == "txt":
        parts = []
        for n, img in enumerate(_iter_pages(srcs), 1):
            parts.append((f"--- Page {n} ---\n" if n > 1 else "") + pytesseract.image_to_string(_prep(img), lang=lang).strip())
        out.write_text("\n\n".join(parts) + "\n", encoding="utf-8")
    else:
        from docx import Document
        from docx.shared import Pt
        doc, first, found = Document(), True, False
        for img in _iter_pages(srcs):
            if not first:
                doc.add_page_break()
            first = False
            for text, heading in _page_paragraphs(img, lang):
                found = True
                p = doc.add_paragraph()
                r = p.add_run(text)
                if heading:
                    r.bold = True
                    r.font.size = Pt(16)
        if not found:
            doc.add_paragraph("(No text was recognised.)")
        doc.save(out)
    return out
