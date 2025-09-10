
# 🧠 CAT CHAT MODEL AUTOPILOT ROUTER

This kit includes:

- model_autopilot.py — Task classifier + intelligent model router
- plugin_router.py — Plugin route patched to use the autopilot
- GUI-compatible model_used return

---

## How to Use

1. Import the router in your plugin runner:

```python
from model_autopilot import model_autopilot
```

2. After fetching available models, determine best:

```python
selected_model = model_autopilot(prompt, available_models)
```

3. Call route_to_model() with selected model and return it:

```python
response = route_to_model(selected_model, prompt)
return { "result": response, "model_used": selected_model }
```

---

## Task Routing Map

| Task Type     | Preferred Model |
|---------------|------------------|
| instruction   | openai           |
| generation    | claude           |
| summarization | openai           |
| plugin forms  | openai           |
| persona role  | claude           |
| general       | openai           |

All fallback-safe.

---

This is the first step in your autonomous Cloud Brain routing system.
