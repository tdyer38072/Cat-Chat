from pathlib import Path
from reportlab.lib.pagesizes import LETTER
from reportlab.pdfgen import canvas
from docx import Document

def export_txt(text:str, out_path:Path):
    out_path.write_text(text, encoding="utf-8")
    return str(out_path)

def export_pdf(text:str, out_path:Path):
    c = canvas.Canvas(str(out_path), pagesize=LETTER)
    width, height = LETTER
    x, y = 72, height - 72  # 1-inch margins
    for line in text.splitlines():
        if y < 72:
            c.showPage()
            y = height - 72
        c.drawString(x, y, line[:120])
        y -= 14
    c.save()
    return str(out_path)

def export_docx(text:str, out_path:Path):
    doc = Document()
    for line in text.splitlines():
        doc.add_paragraph(line)
    doc.save(str(out_path))
    return str(out_path)

def export_all(text:str, folder:Path, basename:str, fmt:str="txt"):
    folder.mkdir(parents=True, exist_ok=True)
    if fmt == "txt":
        return export_txt(text, folder / f"{basename}.txt")
    if fmt == "pdf":
        return export_pdf(text, folder / f"{basename}.pdf")
    if fmt == "docx":
        return export_docx(text, folder / f"{basename}.docx")
    raise ValueError("Unsupported format")
