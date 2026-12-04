from flask import Flask, render_template, request, jsonify
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
import subprocess
import json
import sqlite3
import datetime
import re
import os
import shutil

app = Flask(__name__)
limiter = Limiter(get_remote_address, app=app, default_limits=["50 per hour"])
DB = "audit.db"

def init_db():
    conn = sqlite3.connect(DB)
    try:
        conn.execute("SELECT target FROM audit LIMIT 1")
    except sqlite3.OperationalError:
        conn.execute("DROP TABLE IF EXISTS audit")
    conn.execute("""
        CREATE TABLE IF NOT EXISTS audit (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            target TEXT, type TEXT, ip TEXT, consent INTEGER, timestamp TEXT
        )
    """)
    conn.commit()
    conn.close()

init_db()

def log_audit(target, target_type, ip, consent):
    conn = sqlite3.connect(DB)
    now = datetime.datetime.now(datetime.timezone.utc).isoformat()
    conn.execute("INSERT INTO audit (target, type, ip, consent, timestamp) VALUES (?, ?, ?, ?, ?)",
        (target, target_type, ip, 1 if consent else 0, now))
    conn.commit()
    conn.close()

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/scan-phone", methods=["POST"])
@limiter.limit("20 per hour")
def scan_phone():
    data = request.json or {}
    number = (data.get("number") or "").strip()
    consent = bool(data.get("consent"))

    if not consent: return jsonify({"error": "Authorization required."}), 403
    if not re.match(r"^\+[1-9]\d{7,14}$", number): return jsonify({"error": "E.164 format required."}), 400

    log_audit(number, "phone", request.remote_addr, consent)

    phonsint_path = shutil.which("phonsint")
    if not phonsint_path: return jsonify({"error": "phonsint missing."}), 500

    report_path = os.path.abspath("phone_report.json")
    if os.path.exists(report_path): os.remove(report_path)

    try:
        env = os.environ.copy()
        env["PYTHONUTF8"] = "1"
        env["PYTHONIOENCODING"] = "utf-8"
        subprocess.run([phonsint_path, "-p", number, "--all", "-o", report_path], capture_output=True, text=True, timeout=180, env=env)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

    if not os.path.exists(report_path): return jsonify({"error": "Report not generated."}), 500

    try:
        with open(report_path, "r", encoding="utf-8") as f:
            raw_json = json.load(f)
    except Exception:
        return jsonify({"error": "JSON error."}), 500
    finally:
        if os.path.exists(report_path): os.remove(report_path)

    parsed = []
    if isinstance(raw_json, list):
        for item in raw_json:
            site = item.get("site_name", "Unknown")
            status = str(item.get("status", "")).lower()
            is_registered = "not" not in status and "error" not in status
            
            extra_data = item.get("extra", {})
            media_data = item.get("media", {})
            
            parsed.append({
                "platform": site,
                "registered": is_registered,
                "name": extra_data.get("name", "") if isinstance(extra_data, dict) else "",
                "avatar": media_data.get("avatar", "") if isinstance(media_data, dict) else "",
                "url": item.get("url", "")
            })

    parsed.sort(key=lambda x: x["registered"], reverse=True)
    return jsonify({"results": parsed})

@app.route("/scan-email", methods=["POST"])
@limiter.limit("20 per hour")
def scan_email():
    data = request.json or {}
    email = (data.get("email") or "").strip()
    consent = bool(data.get("consent"))

    if not consent: return jsonify({"error": "Authorization required."}), 403
    if not re.match(r"[^@]+@[^@]+\.[^@]+", email): return jsonify({"error": "Valid email required."}), 400

    log_audit(email, "email", request.remote_addr, consent)

    holehe_path = shutil.which("holehe")
    if not holehe_path: return jsonify({"error": "holehe missing."}), 500

    try:
        env = os.environ.copy()
        env["PYTHONUTF8"] = "1"
        env["PYTHONIOENCODING"] = "utf-8"
        # Saare platforms check karne ke liye (--no-color aur bina filter ke)
        proc = subprocess.run([holehe_path, email, "--no-color"], capture_output=True, text=True, timeout=180, env=env)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

    parsed = []
    lines = proc.stdout.splitlines()
    
    for line in lines:
        line = line.strip()
        # [+] = Registered, [-] = Not Registered
        if "[+]" in line or "[-]" in line:
            if "rate limit" in line.lower() or "email used" in line.lower() or "email not used" in line.lower():
                continue
                
            is_reg = "[+]" in line
            platform = line.replace("[+]", "").replace("[-]", "").strip()
            
            if platform:
                parsed.append({"platform": platform.title(), "registered": is_reg})

    parsed.sort(key=lambda x: x["registered"], reverse=True)
    return jsonify({"results": parsed})

if __name__ == "__main__":
    app.run(debug=True, port=5000)