
from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS
from pathlib import Path

from backend.routes.recognition_routes import recognition_bp

app = Flask(__name__)
CORS(app)

BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"

# Register recognition API routes
app.register_blueprint(recognition_bp)


@app.route("/")
def home():
    return send_from_directory(FRONTEND_DIR, "index.html")


@app.route("/api/status", methods=["GET"])
def status():
    return jsonify({
        "success": True,
        "project": "GestureVoice",
        "message": "Backend is running successfully",
        "recognition": "Connected"
    })


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({
        "status": "healthy"
    })


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False,
        use_reloader=False
    )
