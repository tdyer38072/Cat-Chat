# Exporter for FlameThrower
import csv

def export_outputs(result, inputs):
    fmt = inputs.get("output_format", "csv")
    filename = "flamethrower_output." + fmt
    path = "/mnt/data/" + filename

    if fmt == "csv":
        with open(path, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(result.keys())
            writer.writerow(result.values())
    else:
        text = "\n".join([f"{k.upper()}: {v}" for k, v in result.items()])
        with open(path, "w") as f:
            f.write(text)

    return {"file": filename}
