import os
from urllib.parse import urlsplit

import requests
from flask import Flask, Response, request
from flask_cors import CORS

app = Flask(__name__)
CORS(app)


@app.get("/")
def index():
    return "Lumina API. Use GET /health or POST /api/process."


@app.get("/health")
@app.post("/api/process")
@app.get("/assistant_voice.mp3")
def proxy():
    backend_url = os.environ.get("LUMINA_BACKEND_URL", "").strip().rstrip("/")
    backend = urlsplit(backend_url)
    if backend.scheme != "https" or not backend.hostname:
        return {"error": "Configure LUMINA_BACKEND_URL with the HTTPS backend URL."}, 503

    headers = {
        name: request.headers[name]
        for name in ("Content-Type", "Range")
        if name in request.headers
    }
    try:
        upstream = requests.request(
            request.method,
            backend_url + request.path,
            params=request.args.to_dict(flat=False),
            data=request.get_data(),
            headers=headers,
            timeout=(5, 110),
            allow_redirects=False,
        )
    except requests.Timeout:
        return {"error": "The inference backend timed out."}, 504
    except requests.RequestException:
        return {"error": "The inference backend is unavailable."}, 502

    response = Response(upstream.content, status=upstream.status_code)
    for name in ("Content-Type", "Content-Range", "Accept-Ranges"):
        if name in upstream.headers:
            response.headers[name] = upstream.headers[name]
    response.headers["Cache-Control"] = "no-store"
    return response
