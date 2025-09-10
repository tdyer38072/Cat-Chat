# CanvaInferno Plugin — Full automation + FuelDrop push
from zipmaker import make_template_zip
from fueldrop_uploader import push_to_gumroad

def run_canvainferno(inputs):
    niche = inputs.get("niche", "general")
    templates = [
        f"https://www.canva.com/design/premium-template-{niche}-1",
        f"https://www.canva.com/design/premium-template-{niche}-2",
        f"https://www.canva.com/design/premium-template-{niche}-3",
        f"https://www.canva.com/design/premium-template-{niche}-video"
    ]
    zip_path = make_template_zip(niche, templates)
    metadata = {
        "title": f"{niche.title()} Promo Pack",
        "description": f"Editable Canva templates for {niche} sellers.",
        "price": 15,
        "slug": f"{niche}-templates"
    }
    return push_to_gumroad(zip_path, metadata)
