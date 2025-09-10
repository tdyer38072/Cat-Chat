# 🧠 CAT CHAT — Firelane Builder Skeleton

This is the core structure for the **Firelane Builder**, a smart GUI-based assistant tool that helps users build, visualize, and deploy Firelanes (automated plugin workflows) inside CAT CHAT.

---

## 🔧 Core Concepts

- **Firelane**: A reusable automation blueprint made up of plugins and logic blocks.
- **Plugin**: A tool with defined inputs/outputs that can be used in Firelanes.
- **Builder**: A visual and/or chat-guided interface to create Firelanes.

---

## 📁 Folder Structure

```
FirelaneBuilder/
├── frontend/
│   ├── components/
│   │   ├── FirelaneCanvas.jsx     # Drag-and-drop visual builder
│   │   ├── FirelaneSidebar.jsx    # Plugin and step selector
│   │   ├── FirelanePreview.jsx    # Read-only preview
│   │   └── FirelaneChatAssist.jsx # Chat assistant for building lanes
│   ├── App.jsx
│   └── index.html
│
├── backend/
│   ├── firelane_loader.py         # Loads existing Firelanes from JSON
│   ├── firelane_validator.py      # Validates lane structure and plugins
│   ├── firelane_saver.py          # Saves user-created lanes to disk
│   └── firelane_router.py         # Routes to execute or preview Firelanes
│
└── firelane_schema.json           # Canonical Firelane schema
```

---

## 🚀 Coming Features

- Claude/OpenAI dual model assistant support
- Plugin suggestion engine
- Marketplace export to Fireplace
- Lane versioning + edit history
- Drag-to-fill plugin fields from chat

---

## ✅ Usage

1. Launch CAT CHAT
2. Enter the Firelane Builder
3. Start dragging plugins or chat with assistant
4. Save and reuse or export to share

---

## 🔒 Privacy First

No user automation is ever shared unless explicitly approved. All Firelanes stay local unless exported.