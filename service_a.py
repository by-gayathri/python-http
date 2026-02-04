# service_a.py
from flask import Flask, request, jsonify, g
import time
import logging

SERVICE_NAME = "service-a"

app = Flask(__name__)

# Configure basic logging to stdout
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)

logger = logging.getLogger(SERVICE_NAME)

@app.before_request
def before_request():
    g.start = time.perf_counter()

@app.after_request
def after_request(response):
    latency_ms = (time.perf_counter() - g.start) * 1000
    logger.info(
        f"{SERVICE_NAME} endpoint={request.path} method={request.method} "
        f"status={response.status_code} latency_ms={latency_ms:.1f}"
    )
    return response

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})

@app.route("/echo", methods=["GET"])
def echo():
    msg = request.args.get("msg", "")
    return jsonify({"echo": msg})

if __name__ == "__main__":
    # Run only on localhost:8080
    app.run(host="127.0.0.1", port=8080)
