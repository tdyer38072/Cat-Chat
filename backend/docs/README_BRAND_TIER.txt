
CAT_CHAT - BRAND + PLUGIN TIER KIT

Included:
- plugin_config.json: defines access tier per plugin (Lite/Pro/Agency)
- tier_utils.py: helper to check plugin unlock status
- brand_image_route.py: Flask route to upload and extract brand image info
- brand_vector.json (generated on upload): stores extracted visual identity

Instructions:
1. Drop 'plugin_config.json' into your /config/ folder.
2. Use 'tier_utils.plugin_is_unlocked("plugin_id")' to gate plugin access.
3. Register 'brand_image_route.py' as a Flask blueprint to allow image upload.

Pro Tips:
- Drive plugin is unlocked for Lite users to impress out of the box.
- Agency tier unlocks everything. Future plugin packs can reference plugin_config for upsell logic.
