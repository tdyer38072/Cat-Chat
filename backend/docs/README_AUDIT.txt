
CAT CHAT AUDIT KIT

INCLUDED:
- guardian_check.py: Safety scan for risky/illegal/NSFW/mental health content.
- final_check.py: Production-readiness audit for ports, files, and structure issues.

USAGE:
- Import the functions `run_guardian_check(text)` and `run_final_check()` into your app.
- Use Guardian Mode: 'safe', 'dev', or 'off' (default = safe).
- `run_final_check()` is internal — used before shipping any new CAT CHAT builds.

INTEGRATION:
- Add these to your Flask or command runner.
- You may expand checks based on tier, plugin status, or custom lanes.

Enjoy the peace of mind. CAT CHAT won't let you ship broken tools.
