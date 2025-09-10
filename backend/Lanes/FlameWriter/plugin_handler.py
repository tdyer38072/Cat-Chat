from model_router import get_best_model_response
from exporter import export_outputs
from pexels_helper import fetch_pexels_images
from unsplash_helper import fetch_unsplash_images

def run_flamewriter(inputs):
    result = get_best_model_response(inputs)
    
    if "error" in result:
        return result

    images = []
    if inputs.get("include_images"):
        count = int(inputs.get("image_count", 3))
        provider = inputs.get("image_provider", "Pexels")

        if provider == "Pexels":
            images = fetch_pexels_images(inputs.get("topic", ""), count)
        elif provider == "Unsplash":
            images = fetch_unsplash_images(inputs.get("topic", ""), count)
        elif provider == "Both":
            half = max(1, count // 2)
            images = fetch_pexels_images(inputs.get("topic", ""), half)
            images += fetch_unsplash_images(inputs.get("topic", ""), count - half)
    
    if images:
        result["content"] += "\n\n---\n📸 Images:\n" + "\n".join(images)

    exported = export_outputs(result, inputs)
    return exported