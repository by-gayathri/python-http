# service_b.py
from flask import Flask, request, jsonify, g
import time
import logging
import requests

SERVICE_NAME = "service-b"
UPSTREAM = "http://127.0.0.1:8080"  # service A

app = Flask(__name__)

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

@app.route("/call-echo", methods=["GET"])
def call_echo():
    msg = request.args.get("msg", "")
    upstream_url = f"{UPSTREAM}/echo"
    # Log that we're making an upstream call (start time measured separately)
    call_start = time.perf_counter()
    try:
        # Use a timeout so that if service A is down or slow, we fail fast.
        # Adjust timeout (in seconds) as needed; 1.0 is a reasonable default.
        resp = requests.get(upstream_url, params={"msg": msg}, timeout=1.0)
        call_latency_ms = (time.perf_counter() - call_start) * 1000
        logger.info(
            f"{SERVICE_NAME} upstream_call={upstream_url} params=msg={msg} "
            f"upstream_status={resp.status_code} upstream_latency_ms={call_latency_ms:.1f}"
        )

        # If upstream returned non-200, propagate as 502 Bad Gateway
        if resp.status_code != 200:
            logger.error(f"{SERVICE_NAME} upstream returned non-200: {resp.status_code}")
            return jsonify({"error": "upstream error"}), 502

        data = resp.json()
        combined = {"from_upstream": data, "original_msg": msg}
        return jsonify(combined)

    except requests.exceptions.RequestException as ex:
        # This covers Timeout, ConnectionError, etc.
        call_latency_ms = (time.perf_counter() - call_start) * 1000
        logger.error(
            f"{SERVICE_NAME} upstream_call_failed={upstream_url} params=msg={msg} "
            f"error={ex!r} elapsed_ms={call_latency_ms:.1f}"
        )
        return jsonify({"error": "upstream unavailable", "details": str(ex)}), 503

if __name__ == "__main__":
    # Run on localhost:8081
    app.run(host="127.0.0.1", port=8081)
