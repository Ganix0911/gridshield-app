"""
GridShield Backend - Flask REST API
National Energy Grid Monitoring Platform
"""

import os
import time
import random
import threading
import logging
import json
from datetime import datetime, timezone

from flask import Flask, jsonify, request
from flask_cors import CORS
import psycopg2
from psycopg2.extras import RealDictCursor
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST

# ---------------------------------------------------------------------------
# Logging Setup (JSON format for ELK ingestion)
# ---------------------------------------------------------------------------

class JSONFormatter(logging.Formatter):
    """Simple JSON log formatter for ELK Stack."""
    def format(self, record):
        log_entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
        }
        if record.exc_info and record.exc_info[0]:
            log_entry["exception"] = self.formatException(record.exc_info)
        return json.dumps(log_entry)

handler = logging.StreamHandler()
handler.setFormatter(JSONFormatter())
logging.basicConfig(level=logging.INFO, handlers=[handler])
logger = logging.getLogger("gridshield")

# ---------------------------------------------------------------------------
# Prometheus Metrics
# ---------------------------------------------------------------------------

REQUEST_COUNT = Counter(
    "gridshield_request_total",
    "Total HTTP requests",
    ["method", "endpoint", "status"]
)
REQUEST_LATENCY = Histogram(
    "gridshield_request_latency_seconds",
    "HTTP request latency in seconds",
    ["endpoint"]
)
ERROR_COUNT = Counter(
    "gridshield_errors_total",
    "Total application errors",
    ["type"]
)
TELEMETRY_EVENTS = Counter(
    "gridshield_telemetry_events_total",
    "Total telemetry events generated"
)

# ---------------------------------------------------------------------------
# App Configuration
# ---------------------------------------------------------------------------

app = Flask(__name__)
CORS(app)

def get_db_credentials():
    """
    Retrieve database credentials.
    Priority: Vault -> Environment Variables -> Defaults
    """
    # Try Vault first
    try:
        import hvac
        vault_addr = os.getenv("VAULT_ADDR", "http://vault:8200")
        vault_token = os.getenv("VAULT_TOKEN", "")
        if vault_token:
            client = hvac.Client(url=vault_addr, token=vault_token)
            secret = client.secrets.kv.v2.read_secret_version(path="gridshield/db")
            data = secret["data"]["data"]
            logger.info("Database credentials loaded from Vault")
            return data
    except Exception as e:
        logger.warning(f"Vault unavailable, falling back to env vars: {e}")

    # Fallback to environment variables
    return {
        "host": os.getenv("DB_HOST", "postgres"),
        "port": os.getenv("DB_PORT", "5432"),
        "database": os.getenv("DB_NAME", "gridshield"),
        "user": os.getenv("DB_USER", "gridshield"),
        "password": os.getenv("DB_PASSWORD", "gridshield123"),
    }

def get_db_connection():
    """Create a new database connection."""
    creds = get_db_credentials()
    return psycopg2.connect(
        host=creds["host"],
        port=creds["port"],
        database=creds["database"],
        user=creds["user"],
        password=creds["password"],
        cursor_factory=RealDictCursor,
    )

def init_db():
    """Initialize database tables if they don't exist."""
    retries = 10
    for attempt in range(retries):
        try:
            conn = get_db_connection()
            cur = conn.cursor()

            # Read and execute init_db.sql
            sql_path = os.path.join(os.path.dirname(__file__), "init_db.sql")
            with open(sql_path, "r") as f:
                cur.execute(f.read())

            conn.commit()
            cur.close()
            conn.close()
            logger.info("Database initialized successfully")
            return
        except Exception as e:
            logger.warning(f"DB init attempt {attempt + 1}/{retries} failed: {e}")
            time.sleep(3)
    logger.error("Failed to initialize database after all retries")

# ---------------------------------------------------------------------------
# Middleware - Metrics Collection
# ---------------------------------------------------------------------------

@app.before_request
def before_request():
    request._start_time = time.time()

@app.after_request
def after_request(response):
    latency = time.time() - getattr(request, "_start_time", time.time())
    endpoint = request.path
    REQUEST_COUNT.labels(
        method=request.method,
        endpoint=endpoint,
        status=response.status_code
    ).inc()
    REQUEST_LATENCY.labels(endpoint=endpoint).observe(latency)
    return response

# ---------------------------------------------------------------------------
# API Routes
# ---------------------------------------------------------------------------

@app.route("/health")
def health():
    """Health check endpoint."""
    return jsonify({"status": "healthy", "service": "gridshield-backend"})

@app.route("/api/substations", methods=["GET"])
def get_substations():
    """Get all substations with their latest telemetry."""
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT s.id, s.name, s.location, s.status,
                   t.voltage, t.current_amp, t.temperature, t.timestamp
            FROM substations s
            LEFT JOIN LATERAL (
                SELECT voltage, current_amp, temperature, timestamp
                FROM telemetry
                WHERE substation_id = s.id
                ORDER BY timestamp DESC
                LIMIT 1
            ) t ON true
            ORDER BY s.id;
        """)
        substations = cur.fetchall()
        cur.close()
        conn.close()

        # Convert datetime objects to strings
        result = []
        for row in substations:
            entry = dict(row)
            if entry.get("timestamp"):
                entry["timestamp"] = entry["timestamp"].isoformat()
            result.append(entry)

        logger.info(f"Fetched {len(result)} substations")
        return jsonify(result)
    except Exception as e:
        ERROR_COUNT.labels(type="database").inc()
        logger.error(f"Error fetching substations: {e}")
        return jsonify({"error": str(e)}), 500

@app.route("/api/telemetry", methods=["GET"])
def get_telemetry():
    """Get recent telemetry data."""
    try:
        limit = request.args.get("limit", 50, type=int)
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT t.id, t.substation_id, s.name as substation_name,
                   t.voltage, t.current_amp, t.temperature,
                   t.status, t.timestamp
            FROM telemetry t
            JOIN substations s ON t.substation_id = s.id
            ORDER BY t.timestamp DESC
            LIMIT %s;
        """, (limit,))
        telemetry = cur.fetchall()
        cur.close()
        conn.close()

        result = []
        for row in telemetry:
            entry = dict(row)
            if entry.get("timestamp"):
                entry["timestamp"] = entry["timestamp"].isoformat()
            result.append(entry)

        logger.info(f"Fetched {len(result)} telemetry records")
        return jsonify(result)
    except Exception as e:
        ERROR_COUNT.labels(type="database").inc()
        logger.error(f"Error fetching telemetry: {e}")
        return jsonify({"error": str(e)}), 500

@app.route("/api/simulate-failure", methods=["POST"])
def simulate_failure():
    """Simulate a substation failure (high temp, low voltage)."""
    try:
        conn = get_db_connection()
        cur = conn.cursor()

        # Pick a random substation
        cur.execute("SELECT id, name FROM substations ORDER BY RANDOM() LIMIT 1;")
        substation = cur.fetchone()

        if not substation:
            return jsonify({"error": "No substations found"}), 404

        # Set substation status to 'critical'
        cur.execute(
            "UPDATE substations SET status = 'critical' WHERE id = %s;",
            (substation["id"],)
        )

        # Insert failure telemetry (high temp, low voltage)
        cur.execute("""
            INSERT INTO telemetry (substation_id, voltage, current_amp, temperature, status)
            VALUES (%s, %s, %s, %s, 'critical');
        """, (substation["id"], round(random.uniform(100, 180), 1),
              round(random.uniform(5, 15), 1), round(random.uniform(85, 110), 1)))

        conn.commit()
        cur.close()
        conn.close()

        logger.warning(f"Simulated failure at substation: {substation['name']}")
        return jsonify({
            "message": f"Failure simulated at {substation['name']}",
            "substation_id": substation["id"],
            "type": "critical_failure"
        })
    except Exception as e:
        ERROR_COUNT.labels(type="simulation").inc()
        logger.error(f"Error simulating failure: {e}")
        return jsonify({"error": str(e)}), 500

@app.route("/api/simulate-outage", methods=["POST"])
def simulate_outage():
    """Simulate a communication outage for a substation."""
    try:
        conn = get_db_connection()
        cur = conn.cursor()

        # Pick a random substation
        cur.execute("SELECT id, name FROM substations ORDER BY RANDOM() LIMIT 1;")
        substation = cur.fetchone()

        if not substation:
            return jsonify({"error": "No substations found"}), 404

        # Set substation status to 'offline'
        cur.execute(
            "UPDATE substations SET status = 'offline' WHERE id = %s;",
            (substation["id"],)
        )

        # Insert outage telemetry
        cur.execute("""
            INSERT INTO telemetry (substation_id, voltage, current_amp, temperature, status)
            VALUES (%s, 0, 0, 0, 'offline');
        """, (substation["id"],))

        conn.commit()
        cur.close()
        conn.close()

        logger.warning(f"Simulated outage at substation: {substation['name']}")
        return jsonify({
            "message": f"Outage simulated at {substation['name']}",
            "substation_id": substation["id"],
            "type": "communication_outage"
        })
    except Exception as e:
        ERROR_COUNT.labels(type="simulation").inc()
        logger.error(f"Error simulating outage: {e}")
        return jsonify({"error": str(e)}), 500

@app.route("/metrics")
def metrics():
    """Prometheus metrics endpoint."""
    return generate_latest(), 200, {"Content-Type": CONTENT_TYPE_LATEST}

# ---------------------------------------------------------------------------
# Telemetry Simulator (Background Thread)
# ---------------------------------------------------------------------------

def generate_telemetry():
    """Generate fake telemetry data every 5 seconds."""
    time.sleep(10)  # Wait for DB to be ready
    logger.info("Telemetry simulator started")

    while True:
        try:
            conn = get_db_connection()
            cur = conn.cursor()

            cur.execute("SELECT id FROM substations WHERE status != 'offline';")
            substations = cur.fetchall()

            for sub in substations:
                voltage = round(random.uniform(210, 245), 1)
                current_amp = round(random.uniform(20, 80), 1)
                temperature = round(random.uniform(30, 75), 1)

                # Determine status based on readings
                status = "normal"
                if temperature > 70:
                    status = "warning"
                if voltage < 215:
                    status = "warning"
                if temperature > 85 or voltage < 200:
                    status = "critical"

                cur.execute("""
                    INSERT INTO telemetry (substation_id, voltage, current_amp, temperature, status)
                    VALUES (%s, %s, %s, %s, %s);
                """, (sub["id"], voltage, current_amp, temperature, status))

                # Update substation status
                cur.execute(
                    "UPDATE substations SET status = %s WHERE id = %s;",
                    (status, sub["id"])
                )

                TELEMETRY_EVENTS.inc()

            conn.commit()
            cur.close()
            conn.close()

        except Exception as e:
            logger.error(f"Telemetry generation error: {e}")

        time.sleep(5)

# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    init_db()

    # Start telemetry simulator in background
    simulator = threading.Thread(target=generate_telemetry, daemon=True)
    simulator.start()

    port = int(os.getenv("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
