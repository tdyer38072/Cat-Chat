# === memory_dump_tool.py ===
# 📁 Location: backend/
# 🔍 Purpose: [See spreadsheet — detailed inline comments below]
# =====================================================

import sqlite3
import json
import argparse
from datetime import datetime

DB_PATH = "memory.db"

def fetch_memory(user_id, category=None):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    if category:
        cursor.execute(
            "SELECT title, category, content_json, created_at FROM memory WHERE user_id=? AND category=? ORDER BY created_at DESC",
            (user_id, category)
        )
    else:
        cursor.execute(
            "SELECT title, category, content_json, created_at FROM memory WHERE user_id=? ORDER BY created_at DESC",
            (user_id,)
        )

    rows = cursor.fetchall()
    conn.close()
    return rows

def dump_pretty(rows):
    for title, category, content_json, created_at in rows:
        created = datetime.fromisoformat(created_at) if isinstance(created_at, str) else created_at
        print(f"🧠 [{category}] {title} ({created})")
        try:
            parsed = json.loads(content_json)
            preview = str(parsed)[:200].replace("\n", "\n")
            print("  ", preview, "\n")
        except Exception:
            print("  (Error parsing content)\n")

def export_json(rows, filepath):
    output = []
    for title, category, content_json, created_at in rows:
        try:
            parsed = json.loads(content_json)
        except:
            parsed = content_json
        output.append({
            "title": title,
            "category": category,
            "content": parsed,
            "created_at": created_at
        })
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2)
    print(f"✅ Exported {len(rows)} items to {filepath}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Memory dump/export CLI for CAT CHAT memory.db")
    parser.add_argument("--user_id", required=True, help="User ID to filter memory")
    parser.add_argument("--category", help="Optional category to filter memory")
    parser.add_argument("--out", help="Optional JSON file to export results")

    args = parser.parse_args()
    rows = fetch_memory(args.user_id, args.category)

    if args.out:
        export_json(rows, args.out)
    else:
        dump_pretty(rows)