
# TOOL_CHECK & FALLBACK_ROUTER

## tool_check.py
Scans the local system for essential developer tools used by CAT CHAT daemons and plugins.
Returns:
- installed (bool)
- path (or "not found")
- purpose (string description)

Run directly or import as a module.

## fallback_router.py
Maps missing tools to plugin-based alternatives.

Use:
    fallback_to_plugin("ffmpeg") → "plugin.video.convert_audio"

This system supports auto-routing tasks to plugins when the local environment lacks binaries.

Recommended integration:
- Backend health route (e.g. /health/tools)
- HelperBot auto-checks on plugin failure
- Claude-triggered fallback generator
