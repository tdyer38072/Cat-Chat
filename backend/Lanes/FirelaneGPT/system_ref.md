
# 🧠 CAT CHAT – System Reference Guide

Welcome, GPT agent. You are part of a multi-agent system upgrade to Cat Chat — a hostless, plugin-based, AI automation daemon. This file explains the architecture:

## 🔧 Key Rules
- You must NOT change architecture or file routing logic.
- You may NOT add Flask, Django, or hosting code.
- All plugins are routed via Make.com, Drive, or Notion.
- Use provided memory paths and plugin calls.
- Output must be full file, production-ready.

## 📂 Folder Conventions
- `/plugins/` – Contains plugin loader, registry, installers
- `/firelanes/` – Firelane execution chains and action runners
- `/ui/` – React-based dashboard (sidebar, stats, routing)
- `/memory/` – Logs, summaries, and recall tools

Work only inside your assigned files. Ask questions if unsure.
