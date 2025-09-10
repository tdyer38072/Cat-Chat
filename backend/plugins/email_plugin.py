# === email_plugin.py ===
# 📁 Location: backend/
# 🔍 Purpose: [See spreadsheet — detailed inline comments below]
# =====================================================

import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

DEFAULT_SMTP_SERVER = "smtp.gmail.com"
DEFAULT_SMTP_PORT = 587

def run(payload):
    # Redirected to plugin-style run
    try:
        return send_email(payload)
    except Exception as e:
        return {'error': str(e)}
    config = user_config or {}
    username = config.get("username") or os.getenv("SMTP_USERNAME")
    password = config.get("password") or os.getenv("SMTP_PASSWORD")
    smtp_server = config.get("smtp_server") or DEFAULT_SMTP_SERVER
    smtp_port = int(config.get("smtp_port") or DEFAULT_SMTP_PORT)

    if not username or not password:
        return {"error": "Missing SMTP credentials"}

    try:
        msg = MIMEMultipart()
        msg["From"] = username
        msg["To"] = to_email
        msg["Subject"] = subject
        msg.attach(MIMEText(message, "plain"))

        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()
        server.login(username, password)
        server.sendmail(username, to_email, msg.as_string())
        server.quit()

        return {"success": True, "to": to_email, "subject": subject}
    except Exception as e:
        return {"error": str(e)}