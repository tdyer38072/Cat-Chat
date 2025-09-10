# UNSUBBOT v1 — Email Unsubscriber Tool (AOL/Gmail/IMAP)
# WARNING: For testing only. You must supply your credentials and approve all actions.

import imaplib
import email
import re
import json
from email.header import decode_header
from bs4 import BeautifulSoup
import webbrowser
import os

IMAP_SERVER = "imap.aol.com"  # You can change to imap.gmail.com or other

def clean(text):
    return "".join(c if c.isalnum() else "_" for c in text)

def connect_email(username, password):
    try:
        mail = imaplib.IMAP4_SSL(IMAP_SERVER)
        mail.login(username, password)
        return mail
    except Exception as e:
        print("Login failed:", e)
        return None

def find_unsub_links(msg):
    links = []
    try:
        for part in msg.walk():
            if part.get_content_type() == "text/html":
                html = part.get_payload(decode=True).decode()
                soup = BeautifulSoup(html, "html.parser")
                for a in soup.find_all("a", href=True):
                    if "unsubscribe" in a["href"].lower():
                        links.append(a["href"])
    except:
        pass
    return links

def crawl_and_extract(mail, limit=100):
    mail.select("inbox")
    status, messages = mail.search(None, 'ALL')
    email_ids = messages[0].split()[-limit:]
    found = []

    for eid in reversed(email_ids):
        status, data = mail.fetch(eid, "(RFC822)")
        if status != "OK":
            continue
        msg = email.message_from_bytes(data[0][1])
        subject, encoding = decode_header(msg["Subject"])[0]
        if isinstance(subject, bytes):
            subject = subject.decode(encoding or "utf-8", errors="ignore")

        from_ = msg.get("From", "")
        unsub_links = find_unsub_links(msg)
        if unsub_links:
            found.append({
                "from": from_,
                "subject": subject,
                "unsubscribe_links": unsub_links
            })
    return found

if __name__ == "__main__":
    print("=== UNSUBBOT (AOL/Gmail) ===")
    username = input("Enter your email address: ")
    password = input("Enter your password (app password if 2FA): ")

    mail = connect_email(username, password)
    if mail:
        print("Connected. Scanning for unsubscribe links...")
        results = crawl_and_extract(mail, limit=300)
        os.makedirs("output", exist_ok=True)
        with open("output/unsubscribe_log.json", "w") as f:
            json.dump(results, f, indent=2)
        print(f"✅ Found {len(results)} messages with unsubscribe links.")
        print("Saved to: output/unsubscribe_log.json")
