import io, tempfile, shutil
from pathlib import Path
from flask import Flask, render_template, request, send_file, jsonify
from werkzeug.utils import secure_filename
import converters as c

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 100 * 1024 * 1024  # 100 MB


@app.after_request
def set_security_headers(resp):
    # The page has one inline <script> and no inline styles or external assets.
    resp.headers.setdefault("Content-Security-Policy",
        "default-src 'self'; script-src 'self' 'unsafe-inline'; "
        "style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; "
        "connect-src 'self' blob:; object-src 'none'; base-uri 'self'; "
        "frame-ancestors 'none'")
    resp.headers.setdefault("X-Frame-Options", "DENY")
    resp.headers.setdefault("X-Content-Type-Options", "nosniff")
    resp.headers.setdefault("Strict-Transport-Security", "max-age=31536000; includeSubDomains")
    return resp

MODES = {
    "pdf2word":  {"exts": {".pdf"}, "multi": False},
    "word2pdf":  {"exts": {".doc", ".docx", ".odt", ".rtf"}, "multi": False},
    "img2pdf":   {"exts": c.IMAGE_EXTS, "multi": True},
    "pdf2img":   {"exts": {".pdf"}, "multi": False},
    "ocr":       {"exts": c.IMAGE_EXTS | {".pdf"}, "multi": True},
}


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/languages")
def languages():
    langs = c.ocr_languages()
    return jsonify(available=bool(langs), languages=[{"code": l, "name": c.LANG_NAMES.get(l, l)} for l in langs])


@app.route("/convert/<mode>", methods=["POST"])
def convert(mode):
    if mode not in MODES:
        return jsonify(error="Unknown conversion"), 404
    spec = MODES[mode]
    files = [f for f in request.files.getlist("files") if f.filename]
    if not files:
        return jsonify(error="Please choose a file."), 400
    if not spec["multi"]:
        files = files[:1]
    work = Path(tempfile.mkdtemp(prefix="conv_"))
    try:
        saved = []
        for i, f in enumerate(files):
            name = secure_filename(f.filename) or f"file{i}"
            if Path(name).suffix.lower() not in spec["exts"]:
                return jsonify(error=f"Unsupported file type: {name}"), 400
            p = work / f"{i}_{name}"
            f.save(p)
            saved.append(p)
        out_dir = work / "out"; out_dir.mkdir()
        if mode == "pdf2word":
            out = c.pdf_to_word(saved[0], out_dir, request.form.get("layout") == "exact",
                                request.form.get("lang", "eng"))
        elif mode == "word2pdf":
            out = c.word_to_pdf(saved[0], out_dir)
        elif mode == "img2pdf":
            out = c.images_to_pdf(saved, out_dir / "images.pdf")
        elif mode == "ocr":
            out = c.ocr_convert(saved, out_dir, request.form.get("output", "pdf"),
                                request.form.get("lang", "eng"))
        else:
            out = c.pdf_to_images(saved[0], out_dir, request.form.get("format", "png"),
                                  int(request.form.get("dpi", 150)))
        data = out.read_bytes()
        resp = send_file(io.BytesIO(data), as_attachment=True, download_name=c._clean(out.stem) + out.suffix)
        return resp
    except ValueError as e:
        return jsonify(error=str(e)), 400
    except Exception as e:
        return jsonify(error=f"Conversion failed: {e}"), 500
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
