
from flask import Blueprint, jsonify

from backend.services.recognition_service import recognition_service

recognition_bp = Blueprint(
    "recognition",
    __name__,
    url_prefix="/api/recognition"
)


@recognition_bp.route("/start", methods=["POST"])
def start_recognition():

    started = recognition_service.start()

    if started:
        return jsonify({
            "success": True,
            "message": "Gesture recognition started"
        })

    return jsonify({
        "success": False,
        "message": "Recognition is already running"
    }), 409


@recognition_bp.route("/stop", methods=["POST"])
def stop_recognition():

    recognition_service.stop()

    return jsonify({
        "success": True,
        "message": "Gesture recognition stopped"
    })


@recognition_bp.route("/status", methods=["GET"])
def recognition_status():

    return jsonify(
        recognition_service.get_status()
    )
