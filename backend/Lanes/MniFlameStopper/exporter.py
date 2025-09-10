# Exporter for FlameStopper
def export_outputs(result, inputs):
    fmt = inputs.get("output_format", "txt")
    filename = "flamestopper_output." + fmt
    path = "/mnt/data/" + filename

    if fmt == "csv":
        text = "Caption\n" + "\n".join(result["lines"])
    else:
        text = result["title"] + "\n\n" + "\n".join(result["lines"])

    with open(path, "w") as f:
        f.write(text)

    return {"file": filename}
