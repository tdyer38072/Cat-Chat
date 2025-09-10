# 📁 backend/utils/tier_utils.py

import json

class TierManager:
    def __init__(self, memory_manager=None, plugin_config_path="plugins/plugin_config.json"):
        self.memory_manager = memory_manager
        self.plugin_config_path = plugin_config_path
        self.user_tier = self._get_user_tier()
        self.tier_hierarchy = ["lite", "pro", "agency"]
        self.tier_slots = {
            "lite":    {"memory": 100, "firelanes": 1, "personas": 1},
            "pro":     {"memory": 1000, "firelanes": 5, "personas": 3},
            "agency":  {"memory": 10000, "firelanes": 25, "personas": 10}
        }

    def _get_user_tier(self):
        try:
            if self.memory_manager:
                return self.memory_manager.memory.get("settings", {}).get("tier", "lite")
        except Exception:
            pass
        return "lite"

    def tier_rank(self, tier_name):
        return self.tier_hierarchy.index(tier_name) if tier_name in self.tier_hierarchy else 0

    def plugin_is_unlocked(self, plugin_id):
        try:
            with open(self.plugin_config_path, "r") as f:
                config = json.load(f)
            plugin = config.get(plugin_id, {})
            required = plugin.get("tier_required", "lite")
            return self.tier_rank(self.user_tier) >= self.tier_rank(required)
        except:
            return False

    def max_slots(self, category):
        return self.tier_slots.get(self.user_tier, {}).get(category, 0)

    def show_upgrade_prompt(self, feature_name):
        return f"This {feature_name} feature is only available on Pro or Agency tiers. Upgrade to unlock."

    def features(self):
        return {
            "tier": self.user_tier,
            "memory_slots": self.max_slots("memory"),
            "firelane_slots": self.max_slots("firelanes"),
            "persona_slots": self.max_slots("personas"),
            "plugin_unlocks": self.get_all_plugin_unlocks()
        }

    def get_all_plugin_unlocks(self):
        try:
            with open(self.plugin_config_path, "r") as f:
                config = json.load(f)
            return {
                plugin: self.plugin_is_unlocked(plugin)
                for plugin in config.keys()
            }
        except:
            return {}