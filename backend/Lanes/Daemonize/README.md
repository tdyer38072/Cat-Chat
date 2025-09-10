# 📜 LegalDocs Daemon — Firelane + Standalone GUI

Professional legal-helper for creators and small businesses. It **generates**, **translates**, **explains in plain English**, and **compliance-fixes** legal text (e.g., captions under FTC rules). Exports clean `.txt` / `.pdf` / `.docx` files for editing and sharing.  
> **Important:** This software is **not a law firm** and **does not provide legal advice**. See **LEGAL_NOTICES.md** inside this folder.

---

## ✨ What It Does
- **Generate policies:** Refund Policy, Terms of Use, Privacy Policy, Affiliate Disclosure.
- **Translate legal text:** English, Spanish, French, German (offline placeholder; can enhance via model keys).
- **Explain in plain English:** Summarize contracts, leases, TOS, privacy policies into readable bullets.
- **Fix caption compliance:** Creates **disclosure suggestions** for social posts (e.g., `#ad`, “Sponsored”).
- **Export-ready files:** `.txt` / `.pdf` (ReportLab) / `.docx` (Designrr/KDP-safe paragraphs).

> This app does **not** process or require images.

---

## 🧩 Architecture (mirrors FlameWriter for consistency)
- **Electron GUI:** `gui/index.html`, `gui/bridge.js`, `gui/main.js` (professional dark business theme; typing-dots while running).
- **Runner:** `python/legaldocs_runner.py` (offline-first; routes tasks; date-stamped outputs).
- **Exporter:** `python/exporter.py` (txt/pdf/docx).
- **Env keys:** `python/env_helper.py` (reads/writes `.env` for keys and upgrade link).
- **Plugin Router (optional):** `plugins/plugin_handler.py` (Claude/OpenAI enhancement stub).
- **Firelane config:** `lane.json` (CAT CHAT integration).

---

## 🔌 Keys & Offline Mode
- Works **offline** with rule-based templates.
- If you add keys, the router can enhance drafts:
  - `OPENAI_API_KEY`
  - `ANTHROPIC_API_KEY`
- Optional: `FLAMEWRITER_UPGRADE_URL` to show an **Upgrade to FlameWriter** button in the GUI.

Create `python/.env` (auto-created when you save keys via app logic or add manually):
```
OPENAI_API_KEY=...
ANTHROPIC_API_KEY=...
FLAMEWRITER_UPGRADE_URL=https://www.lookahcat.com
```

---

## 🖥️ Run the Standalone GUI
```bash
# 1) Python deps (exports)
pip install python-docx reportlab

# 2) Electron app
cd gui
npm install electron --save-dev
npx electron .
```

- Click **Save Folder** to choose output directory.
- Click **Run** to generate/translate/explain/fix.
- Preview appears on the right; files are saved to your folder.

---

## 🔥 CAT CHAT Firelane (Pro/Agency)
1. Drop this folder into your CAT CHAT `lanes/` directory.
2. Ensure the router invokes `legaldocs_plugin` → `python/legaldocs_runner.py`.
3. `lane.json` inputs:
   - `task`: Translate | Explain | Generate Policy | Fix Compliance
   - `language`: English | Spanish | French | German
   - `policy_type`: Refund Policy | Terms of Use | Privacy Policy | Affiliate Disclosure
   - `text`: freeform
   - `tone`: Professional | Plain-English | Formal | Friendly
   - `output_format`: txt | pdf | docx
   - `cta_upgrade_link`: optional (surfaces the FlameWriter upsell button)

---

## ⚖️ Legal & Compliance (Overview)
- **Not a law firm / No attorney-client relationship.**
- **Information and software only**; outputs must be **reviewed by a qualified professional**.
- FTC **endorsement disclosure** best practices are surfaced for captions (e.g., `#ad`, “Sponsored”).  
- See **LEGAL_NOTICES.md** for full disclaimers and model language you can insert into website/app/marketing materials.

---

## Localization
- Languages included in the UI: **English, Spanish, French, German**.
- Add more by editing dropdown lists in `gui/index.html` and `lane.json` (same value set).

---

## Changelog
- v1.0.0 — Initial release (GUI + Firelane, exports, offline rules, upgrade button).

---

© 2025 LookahCat / CAT CHAT — All rights reserved.
