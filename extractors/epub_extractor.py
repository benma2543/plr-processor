import ebooklib
from ebooklib import epub
from bs4 import BeautifulSoup

def extract_epub_text(file_path: str) -> str:
    book = epub.read_epub(file_path)
    chapters = []
    for item in book.get_items():
        if item.get_type() == ebooklib.ITEM_DOCUMENT:
            soup = BeautifulSoup(item.get_content(), "html.parser")
            text = soup.get_text(separator="\n", strip=True)
            if text:
                chapters.append(text)
    return "\n\n---CHAPTER BREAK---\n\n".join(chapters)