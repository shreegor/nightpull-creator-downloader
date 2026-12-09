# NIGHTPULL — Creator Video Studio (v2)

A mobile-friendly Flask video converter for files you own or are authorized to process.

## What it does
- Upload a local video file from your phone/computer, OR paste a public direct video-file URL.
- Convert to 480p, 720p, 1080p or 4K output using FFmpeg.
- Export MP4 (H.264 video + AAC audio).
- Scales down to the selected height; it does not upscale a lower-resolution source to invent detail.
- 500 MB upload/download-source cap in this demo.

## Important YouTube limitation
This app does **not** download from YouTube watch-page URLs, extract restricted YouTube streams, bypass DRM, or circumvent platform download controls. A YouTube URL such as `youtube.com/watch?v=...` is not a direct media-file URL and will be rejected. Use YouTube's official download/offline features or creator-provided authorized exports where applicable.

## Run locally
Requires Python 3.10+ and FFmpeg installed and available on PATH.

1. Extract this ZIP.
2. Open a terminal in the project folder.
3. Install Python packages: `pip install -r requirements.txt`
4. Install FFmpeg for your operating system and ensure `ffmpeg -version` works.
5. Run: `python app.py`
6. Visit `http://127.0.0.1:5000`.

## Deploy free on Render
This repository includes a Dockerfile that installs FFmpeg.

1. Create a GitHub repository, e.g. `nightpull-creator-downloader`.
2. Upload the complete project contents, including `Dockerfile`, `render.yaml`, `app.py`, `templates/`, and `static/`.
3. In Render, choose **New + → Blueprint** and connect the GitHub repository.
4. Render reads `render.yaml` and builds the Docker image.
5. Open the Render-provided `onrender.com` address.

Free hosting limits, sleep behavior, processing time, memory, bandwidth and availability can change. Video conversion is resource-intensive; large files may fail or exceed free-tier limits. This demo stores temporary processing files on ephemeral server storage and is not designed for high-volume public use.

## Security before public launch
This is a learning/demo project. Public URL fetching and file conversion need production-grade security controls, rate limits, authentication, abuse monitoring, strict egress controls and cleanup policies. Only process media you have the right to download and convert.
