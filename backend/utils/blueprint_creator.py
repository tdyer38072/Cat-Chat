# === blueprint_creator.py ===
# 📁 Location: backend/
# 🔍 Purpose: [See spreadsheet — detailed inline comments below]
# =====================================================


# blueprint_creator.py — GPT scenario blueprint stub (CAT CHAT)

def generate_blueprint(name="Sample", tone="neutral", goal="inform"):
    """
    Generate a simple GPT prompt blueprint for use in Firelanes or plugin flows.
    """
    return {
        "scenario": "generic_generation",
        "instructions": f"Create content about {name} with a {tone} tone that helps {goal}.",
        "tone": tone,
        "goal": goal
    }

# Example usage:
if __name__ == "__main__":
    sample = generate_blueprint("FlameWriter", "bold", "convert readers")
    print(sample)
