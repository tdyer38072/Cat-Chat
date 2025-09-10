# HQ Backend Quick-Start

This document outlines your backend (`app.py`) endpoints, their purpose, and which frontend features call them.

---

## **Core Backend Info**
- **Framework:** Flask
- **Deployment:** Fly.io or local
- **Access Control:** All modifying routes require `access_tokens` query or JSON body field.
- **Memory:** Stored in `folder_map.json`, `bot_registry.json`, and `command_registry.json`.

---

## **Endpoints Overview**

### 1. Chat & GPT
| Endpoint | Method | Purpose | Frontend Caller |
|----------|--------|---------|-----------------|
| `/chat` | POST | HQ chat with personality, optional memory recall | Main Chat panel in `App.jsx` |
| `/gpt` | POST | Flexible GPT endpoint, model choice, Claude fallback | Not yet wired in frontend |
| `/code` | POST | Code generation with HQ personality | Internal use / potential code-gen UI |
| `/daemon/chat` | POST | Daemon-mode chat | Not yet wired in frontend |
| `/daemon/code` | POST | Daemon-mode code generation | Not yet wired in frontend |

---

### 2. Plugins
| Endpoint | Method | Purpose | Frontend Caller |
|----------|--------|---------|-----------------|
| `/pluginAction` | POST | Executes one of the integrated plugins (blaze, claude, dropbox, email, fly, make, notion, whisper) | PluginRunner.jsx |

---

### 3. Drive Management
| Endpoint | Method | Purpose | Frontend Caller |
|----------|--------|---------|-----------------|
| `/upload-drive` | POST | Upload file to Google Drive | DriveUploader.jsx, `App.jsx` memory upload |
| `/drive/list` | GET | List files in a Drive folder | DriveBrowser.jsx |
| `/drive/download` | GET | Download file from Drive | DriveBrowser.jsx download button |
| `/drive/create-folder` | POST | Create a Drive folder | Not yet wired |
| `/drive/delete` | POST | Delete a file/folder in Drive | Not yet wired |
| `/drive/move` | POST | Move a file/folder in Drive | Not yet wired |
| `/drive/rename` | POST | Rename a file/folder in Drive | Not yet wired |
| `/drive/metadata` | GET | Get file/folder metadata | Not yet wired |

---

### 4. Memory Management
| Endpoint | Method | Purpose | Frontend Caller |
|----------|--------|---------|-----------------|
| `/memory` | GET | Retrieve current backend memory | MemoryManager.jsx |
| `/inject-memory` | POST | Replace backend memory | MemoryManager.jsx |
| `/recall-memory` | GET | Reload latest memory snapshots from Drive | Not yet wired |

---

### 5. Automation & External Integrations
| Endpoint | Method | Purpose | Frontend Caller |
|----------|--------|---------|-----------------|
| `/forward` | POST | Forward JSON to Make.com webhook | Not yet wired |
| `/webhook/<target>` | POST | Forward to Make.com scenario based on env var | Not yet wired |
| `/fallback` | POST | Anthropic Claude fallback | Not yet wired |
| `/slack-hook` | POST | Send payload to Slack webhook | Not yet wired |
| `/notion-log` | POST | Placeholder for Notion logging | Not yet wired |
| `/dropbox-upload` | POST | Placeholder for Dropbox upload | Not yet wired |
| `/airtable-log` | POST | Placeholder for Airtable logging | Not yet wired |
| `/canva-auth` | GET/POST | Placeholder for Canva OAuth | Not yet wired |
| `/github-push` | POST | Placeholder for GitHub push events | Not yet wired |

---

## **Plugin Scripts**
These Python files are in the same folder as `app.py` and are called by `/pluginAction`:
- `blaze_plugin.py`
- `claude_plugin.py`
- `dropbox_plugin.py`
- `email_plugin.py`
- `fly_plugin.py`
- `make_plugin.py`
- `notion_plugin.py`
- `whisper_plugin.py`

---

## **Frontend to Backend Map**
| Frontend Feature | Calls Backend Endpoint |
|------------------|------------------------|
| **SettingsPanel** | (No direct call) |
| **PluginRunner** | `/pluginAction` |
| **DriveUploader** | `/upload-drive` |
| **DriveBrowser** | `/drive/list`, `/drive/download` |
| **MemoryManager** | `/memory`, `/inject-memory` |
| **Main Chat Panel** | `/chat` |

---

## **Deployment Checklist**
1. Ensure all plugin `.py` files are in same folder as `app.py`.
2. Use patched `app.py` with `/pluginAction` route.
3. Deploy to Fly.io or run locally with Waitress:  
   ```bash
   python app.py
   ```
4. Set `ACCESS_TOKENS` env var to match frontend config.
5. Connect from frontend SettingsPanel with correct URL and token.

