# 🚀 FuelDrop Firelane – Project Spec (CAT CHAT)

**Name:** FuelDrop  
**Type:** Firelane  
**Function:** Upload digital products to marketplaces starting with Gumroad.  
**Integration:** CAT CHAT modular lane (runnable via `firelane_runner.py`)  
**Tier Unlocks:** Gumroad (default), Etsy (plugin unlock), others planned

---

## 🛠 Features

- Uploads product metadata and files to Gumroad via API
- Requires user API key
- Modular architecture (easy plugin expansion: Etsy, Ko-fi, Payhip)
- Returns post URL and submission payload
- Includes plugin lock detection

---

## 🔑 Inputs (via `run_firelane(config)`)

```json
{
  "mode": "gumroad",
  "api_keys": { "gumroad": "your_gumroad_key" },
  "product": {
    "title": "Viral Template Pack",
    "desc": "Your content shortcut",
    "price": 12.00,
    "files": ["template.zip"]
  }
}
```

---

## 📤 Output

```json
{
  "status": "success",
  "platform": "gumroad",
  "product_url": "https://gumroad.com/l/viral-template-pack",
  "payload": {
    "name": "...",
    "description": "...",
    "price": 1200,
    "files": [...]
  }
}
```

---

## 🔒 Plugin Enforcement

- `"etsy"` mode returns lock error unless plugin unlocked
- Future plugins can follow same pattern

---

## 🧩 File Structure

- `fueldrop_lane.py` – core Firelane logic
- Optional: `fueldrop_utils.py` – shared payload builders
- `/plugins/` – additional upload APIs
- `plugin_config.json` – governs unlock rules

---

## 🧠 Next Steps

- Wire this Firelane into `firelane_runner.py`
- Build GUI trigger (dropdown: Gumroad, Etsy)
- Add Claude/GPT tag generation helper (optional)
- Begin plugin handler for Etsy

---

**Status:** ✅ Gumroad lane active & stubbed  
**Next Plugin:** Etsy uploader

