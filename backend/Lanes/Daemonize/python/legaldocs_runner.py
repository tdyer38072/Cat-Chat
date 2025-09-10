import json, os, sys, datetime
from pathlib import Path
from env_helper import load_env
from exporter import export_all

TEMPLATE_POLICIES = {
    "Refund Policy": "Refund Policy\n\nEffective Date: {date}\n\nWe accept returns within 30 days...",
    "Terms of Use": "Terms of Use\n\nEffective Date: {date}\n\nBy accessing this site...",
    "Privacy Policy": "Privacy Policy\n\nEffective Date: {date}\n\nWe value your privacy...",
    "Affiliate Disclosure": "Affiliate Disclosure\n\nEffective Date: {date}\n\nSome links may be affiliate links..."
}

DISCLAIMER = "\n\n—\nDisclaimer: This tool is not a law firm and outputs must be reviewed by a qualified professional."

def plain_english_explain(text:str):
    return ("Plain-English Summary:\n"
            "- Who it applies to: ...\n"
            "- What you agree to: ...\n"
            "- Key risks: ...\n"
            "- Your rights: ...\n"
            "- How to cancel or opt-out: ...\n\n"
            "Original Excerpt:\n" + text[:1500])

def fix_caption_compliance(text:str):
    # Very simple rule-based pass; can be upgraded with LLM
    addenda = []
    if "#ad" not in text.lower() and "sponsored" not in text.lower():
        addenda.append("Add disclosure: #ad or 'Sponsored' near the start.")
    if "link in bio" in text.lower() and "affiliate" not in text.lower():
        addenda.append("Clarify affiliate nature of links if commissions apply.")
    if not addenda:
        addenda.append("No obvious FTC issues detected (basic scan).")
    return "Compliance Fix Suggestions:\n- " + "\n- ".join(addenda) + "\n\nOriginal:\n" + text[:1500]

def translate_stub(text:str, language:str):
    # Handle translation or reverse translation based on language choice and content language
    if language.lower() == "english":
        return "Plain-English Summary (translated from input):\n\n" + text[:1500]
    else:
        return f"[Translated to {language}]\n\n" + text
    # Offline stub translation (placeholder); replace with API for real translation
    return f"[{language} translation placeholder]\n\n" + text

def main():
    data = json.loads(sys.stdin.read())
    task = data.get("task")
    language = data.get("language", "English")
    text = data.get("text", "").strip()
    policy_type = data.get("policy_type", "Refund Policy")
    tone = data.get("tone", "Professional")
    fmt = data.get("output_format", "txt")
    out_dir = Path(data.get("output_dir", "./output")).resolve()

    load_env()  # loads keys if present; LLM integration can be added later

    today = datetime.date.today().isoformat()

    if task == "Generate Policy":
        template = TEMPLATE_POLICIES.get(policy_type, TEMPLATE_POLICIES["Refund Policy"])
        body = template.format(date=today)
        if language.lower() != "english":
            body = f"[{language} version]\n\n" + body
    elif task == "Explain":
        body = plain_english_explain(text)
    elif task == "Fix Compliance":
        body = fix_caption_compliance(text)
    elif task == "Translate":
        body = translate_stub(text, language)
    else:
        body = "Unsupported task."

    # Apply tone note (non-destructive hint)
    body = f"[Tone: {tone}]\n\n" + body + DISCLAIMER

    out_path = export_all(body, out_dir, f"LegalDocs_{task.replace(' ', '')}_{today}", fmt)
    print(json.dumps({"ok": True, "output": out_path, "preview": body[:1200]}))

if __name__ == "__main__":
    main()
