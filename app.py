from pathlib import Path
from flask import Flask, make_response, send_from_directory

BASE_DIR = Path(__file__).resolve().parent
HTML_FILE = BASE_DIR / "index.html"

app = Flask(__name__, static_folder=None)


@app.get("/")
def home():
    """Serve the original Learning Priorities HTML without modifying it."""
    if not HTML_FILE.is_file():
        return "File index.html tidak ditemukan. Letakkan index.html satu folder dengan app.py.", 404

    response = make_response(send_from_directory(BASE_DIR, "index.html"))
    response.headers["Cache-Control"] = "no-cache"
    response.headers["X-Content-Type-Options"] = "nosniff"
    return response


@app.get("/health")
def health():
    """Simple server status endpoint."""
    return {"status": "ok", "app": "Learning Priorities"}


if __name__ == "__main__":
    # Accessible from the same computer and devices on the same local network.
    app.run(host="0.0.0.0", port=5000, debug=False)
