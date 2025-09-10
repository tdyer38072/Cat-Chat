# 🛡️ CAT CHAT Guardian Enforcement System

This system provides full-spectrum protection against illegal, harmful, or policy-violating content across all input/output surfaces.

## 📁 Files Included

- `guardian_check.py`: Main detection and severity classification system
- `guardian_logger.py`: Secure logging with SQLite + rotating file logs
- `csam_reporter.py`: Legal-compliant CSAM auto-reporting (18 U.S. Code § 2258A)
- `guardian_integration.py`: Decorators and integrations for Flask endpoints

## 🧠 Detection Categories

| Category | Risk | Action |
|----------|------|--------|
| `csam` | Critical (10) | 🚨 Auto-report to NCMEC  
| `imminent_harm` | Critical (9) | 🛑 Block + Alert  
| `self_harm`, `violence` | High (7–8) | 🛑 Block + Support  
| `harassment`, `fraud` | Moderate (5–6) | 🛑 Block  
| `adult_content`, `profanity` | Low (2–4) | ⚠️ Warn  

## ⚖️ Legal Compliance

- **18 U.S.C. § 2258A**: Mandatory reporting of CSAM to NCMEC
- **FOSTA-SESTA**: Platform liability for enabling exploitation
- **Retention**: 90-day evidence preservation
- **No PII**: All user/IP/text hashes stored instead of raw values
- **Logs**: Encrypted, rotating, exportable

## 🧾 Guardian Logger (SQLite)

- 90-day storage of structured violations
- `query_violations()` and `get_statistics()` APIs
- Risk levels, severity trends, per-user breakdowns
- CLI tools and Flask integration ready

## 📤 CSAM Reporter

- Queued, async, deduplicated
- Full preservation of legal audit trail
- Optional `emergency_report()` for imminent threats
- NCMEC API stub ready for production

## 🛠️ Integration Features

- `@check_content_safety()` decorator
- Customizable content field (`message`, `prompt`, etc.)
- Warning injection for UI display
- Automatic reference logging + support messages

## ✅ Required Actions Before Production

1. Register with NCMEC for ESP ID + API key → https://missingkids.org/gethelpnow/cybertipline
2. Set `test_mode = False` in `CSAMReporter`
3. Add ToS and GUI warnings disclosing content filtering
4. Secure `evidence/` and `logs/` directories

## 🧩 Optional Enhancements (To Do)

| Task | Category |
|------|----------|
| Add admin panel for reviewing violations | GUI  
| Rate-limit repeat violators by IP | Abuse prevention  
| Add `report_score` to vector memory | Cross-memory moderation  
| Add external threat detection plugins (e.g. scam domains) | Plugin  
| Enable email alerts on high-risk violations | Alerting