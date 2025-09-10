# Simulates ZIP creation from template links
def make_template_zip(niche, links):
    name = f"/mnt/data/{niche}_canva_templates.zip"
    with open("/mnt/data/README.txt", "w") as f:
        f.write("Included Canva Links:\n" + "\n".join(links))
    import zipfile
    with zipfile.ZipFile(name, "w") as zipf:
        zipf.write("/mnt/data/README.txt", arcname="README.txt")
    return name
