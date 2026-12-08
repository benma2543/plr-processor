import pymupdf

def extract_pdf_text(file_path: str) -> str:
    doc = pymupdf.open(file_path)
    pages = []
    for page in doc:
        pages.append(page.get_text())
    doc.close()
    return "\n\n---PAGE BREAK---\n\n".join(pages)