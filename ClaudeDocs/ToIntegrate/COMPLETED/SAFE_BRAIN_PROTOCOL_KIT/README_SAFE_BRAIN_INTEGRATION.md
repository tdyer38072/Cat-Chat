
# 🧠 CAT CHAT CLEAN BRAIN PROTOCOL: INTEGRATION INSTRUCTIONS

### 📁 File: `safe_payload_splitter.py`

---

### 🔧 Step 1: Import the module

In all generators, plugins, or routes where output is created:

```python
from safe_payload_splitter import write_logs
```

---

### 🧩 Step 2: Pass full payloads to logger

Anywhere output is created and you'd normally log or save:

```python
write_logs({
  "prompt": user_prompt,
  "output": result,
  "model_used": model_used,
  "plugin_id": plugin_id,
  "task_type": "plugin",
  "success_score": score,
  "guardian_passed": passed_guardian,
})
```

---

### 🔐 Step 3: `BAD_FIELDS` are automatically stripped

- No need to scrub data manually
- Anything like `api_key`, `email`, `persona`, `memory`, `prompt`, or `output` is **never written to cloud logs**
- Safe logs saved to `/cloudbrain_logs/`
- Full logs always saved to `/private_logs/`

---

### 🔄 Step 4: Enable or disable via `cat_chat_settings.json`

```json
{
  "SAFE_BRAIN_MODE": true
}
```

If `false`, no cloud logs will be written.

---

### 🧪 Step 5: Optional validation

To manually test a cloud log:

```bash
cat cloudbrain_logs/cloud_*.json
```

Should contain **only** metadata and no private content.
