import os, re, ipaddress, socket, tempfile, subprocess
from urllib.parse import urlparse, unquote
from flask import Flask, render_template, request, send_file
import requests

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 500 * 1024 * 1024
MAX_BYTES = 500 * 1024 * 1024
ALLOWED_QUALITIES = {"480p": 480, "720p": 720, "1080p": 1080, "1440p": 1440, "4K": 2160}
UA = "NightPull/2.0 authorized-media-tool"

def public_url(raw):
    if not raw or len(raw) > 2048:
        return False
    p = urlparse(raw)
    if p.scheme not in ("http", "https") or not p.hostname or p.username or p.password:
        return False
    try:
        infos = socket.getaddrinfo(p.hostname, p.port or (443 if p.scheme == "https" else 80))
        return all(ipaddress.ip_address(x[4][0]).is_global for x in infos)
    except (OSError, ValueError):
        return False

def safe_name(name):
    name = unquote(name or "nightpull-video")
    name = re.sub(r"[^A-Za-z0-9._-]+", "_", name).strip("._")
    return (name[:80] or "nightpull-video")

def ffmpeg_available():
    try:
        subprocess.run(["ffmpeg", "-version"], capture_output=True, timeout=5, check=True)
        return True
    except Exception:
        return False

@app.get("/")
def home():
    return render_template("index.html", ffmpeg=ffmpeg_available())

@app.post("/process")
def process():
    url = request.form.get("url", "").strip()
    quality = request.form.get("quality", "1080p")
    if quality not in ALLOWED_QUALITIES:
        return render_template("index.html", error="Choose a valid quality.", ffmpeg=ffmpeg_available()), 400
    upload = request.files.get("video_file")
    if not upload and not public_url(url):
        return render_template("index.html", error="Upload a video you own, or provide a public direct video-file URL.", ffmpeg=ffmpeg_available()), 400

    tmpdir = tempfile.mkdtemp(prefix="nightpull_")
    input_path = os.path.join(tmpdir, "source")
    output_path = os.path.join(tmpdir, "nightpull_" + quality.lower() + ".mp4")
    try:
        if upload and upload.filename:
            upload.save(input_path)
            if os.path.getsize(input_path) > MAX_BYTES:
                raise ValueError("File exceeds the 500 MB limit.")
            source_name = safe_name(os.path.splitext(upload.filename)[0])
        else:
            try:
                with requests.get(url, headers={"User-Agent": UA}, stream=True, allow_redirects=False, timeout=(10, 30)) as r:
                    if r.is_redirect:
                        raise ValueError("Redirecting URLs are not supported. Use the final direct file URL.")
                    r.raise_for_status()
                    ctype = r.headers.get("Content-Type", "").lower()
                    if not (ctype.startswith("video/") or "octet-stream" in ctype):
                        raise ValueError("The URL must point directly to a video file, not a YouTube watch page.")
                    total = 0
                    with open(input_path, "wb") as f:
                        for chunk in r.iter_content(1024 * 1024):
                            if chunk:
                                total += len(chunk)
                                if total > MAX_BYTES:
                                    raise ValueError("File exceeds the 500 MB limit.")
                                f.write(chunk)
                source_name = safe_name(os.path.splitext(urlparse(url).path.rsplit("/", 1)[-1])[0])
            except requests.RequestException as e:
                raise ValueError("Could not fetch that direct video URL.") from e

        # Scale down only; never upscale beyond source dimensions. Keep aspect ratio.
        height = ALLOWED_QUALITIES[quality]
        vf = f"scale=-2:min(ih\\,{height})"
        cmd = [
            "ffmpeg", "-y", "-i", input_path, "-vf", vf,
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
            "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
            output_path
        ]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=900)
        if result.returncode != 0 or not os.path.exists(output_path):
            raise ValueError("Could not convert this file. It may be unsupported or corrupted.")
        return send_file(output_path, as_attachment=True,
                         download_name=f"{source_name}_{quality}.mp4",
                         mimetype="video/mp4")
    except ValueError as e:
        shutil.rmtree(tmpdir, ignore_errors=True)
        return render_template("index.html", error=str(e), ffmpeg=ffmpeg_available()), 400
    except subprocess.TimeoutExpired:
        shutil.rmtree(tmpdir, ignore_errors=True)
        return render_template("index.html", error="Processing took too long. Try a shorter or smaller video.", ffmpeg=ffmpeg_available()), 408

@app.errorhandler(413)
def too_large(_):
    return render_template("index.html", error="File is larger than the 500 MB limit.", ffmpeg=ffmpeg_available()), 413

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)
