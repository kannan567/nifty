from flask import Flask, jsonify
from flask_cors import CORS

from services.fpi_country_flows import build_country_flow_payload
from services.market_data import build_dashboard_payload

app = Flask(__name__)
CORS(app, resources={r"/api/*": {"origins": "*"}})


@app.get("/health")
def health():
    return jsonify({"status": "ok"})


@app.get("/api/dashboard")
def dashboard():
    return jsonify(build_dashboard_payload())


@app.get("/api/country-flows")
def country_flows():
    return jsonify(build_country_flow_payload())


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5050, debug=True)
