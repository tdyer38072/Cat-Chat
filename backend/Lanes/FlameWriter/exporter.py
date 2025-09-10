from pathlib import Path
from datetime import datetime

def export_outputs(result, inputs):
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet
    from docx import Document
    from ebooklib import epub

    mode = inputs.get("mode", "generic").lower()
    tool = inputs.get("export_tool", "Generic")
    title = result.get("title", "FlameWriter Output")
    content = result.get("content", "")
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    folder = Path(f"/mnt/data/flamewriter_output_{mode}_{tool}_{timestamp}")
    folder.mkdir(parents=True, exist_ok=True)

    # Always output a TXT fallback
    txt_path = folder / "output.txt"
    with open(txt_path, "w", encoding="utf-8") as f:
        f.write(f"{title}\n\n{content}")

    outputs = {"txt": txt_path.name}

    # Designrr (.docx)
    if tool.lower() == "designrr":
        doc = Document()
        doc.add_heading(title, 0)
        for paragraph in content.split("\n\n"):
            doc.add_paragraph(paragraph.strip())
        doc_path = folder / "output.docx"
        doc.save(doc_path)
        outputs["docx"] = doc_path.name

    # KDP (.epub)
    elif tool.lower() == "kdp":
        book = epub.EpubBook()
        book.set_identifier("flamewriter-kdp")
        book.set_title(title)
        book.set_language("en")
        book.add_author("FlameWriter User")

        html_content = "<h1>{}</h1><p>{}</p>".format(title, content.replace("\n", "<br/>"))
        c1 = epub.EpubHtml(title=title, file_name='chap_1.xhtml', lang='en')
        c1.content = html_content

        book.add_item(c1)
        book.toc = (epub.Link('chap_1.xhtml', title, 'chap_1'),)
        book.add_item(epub.EpubNcx())
        book.add_item(epub.EpubNav())
        book.spine = ['nav', c1]

        epub_path = folder / "output.epub"
        epub.write_epub(str(epub_path), book, {})
        outputs["epub"] = epub_path.name

    # Canva (.pdf)
    elif tool.lower() == "canva":
        from reportlab.lib.pagesizes import letter
        styles = getSampleStyleSheet()
        pdf_path = folder / "output.pdf"
        doc = SimpleDocTemplate(str(pdf_path), pagesize=letter)
        story = [Paragraph(title, styles["Title"]), Spacer(1, 12)]
        for para in content.split("\n\n"):
            story.append(Paragraph(para.strip(), styles["Normal"]))
            story.append(Spacer(1, 10))
        doc.build(story)
        outputs["pdf"] = pdf_path.name

    return {
        "file": txt_path.name,
        "folder": str(folder),
        "formats": list(outputs.keys()),
        "tool": tool
    }