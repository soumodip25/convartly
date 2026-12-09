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


def pdf_to_word(src, out_dir, keep_layout=False):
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
    _soffice(["--infilter=writer_pdf_import", "--convert-to", "docx:MS Word 2007 XML",
              "--outdir", str(out_dir), str(src)], out_dir)
    if not out.exists() or out.stat().st_size == 0:
        raise RuntimeError("PDF to Word conversion failed.")
    return out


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
