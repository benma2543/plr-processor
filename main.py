from fastapi import FastAPI, File, UploadFile, HTTPException
import aiofiles
from pathlib import Path
import uuid

from extractors.pdf_extractor import extract_pdf_text
from extractors.epub_extractor import extract_epub_text

app = FastAPI()
UPLOAD_DIR = Path("/app/uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

ALLOWED_EXTENSIONS = {".pdf", ".epub", ".docx", ".txt"}


@app.post("/upload")
async def upload_multiple_files(files: list[UploadFile] = File(...)):
    results = []
    for file in files:
        ext = Path(file.filename).suffix.lower()
        if ext not in ALLOWED_EXTENSIONS:
            results.append({
                "original_name": file.filename,
                "status": "rejected",
                "error": f"Unsupported format: {ext}"
            })
            continue

        safe_name = f"{uuid.uuid4().hex}{ext}"
        file_path = UPLOAD_DIR / safe_name

        async with aiofiles.open(file_path, "wb") as buffer:
            while content := await file.read(1024 * 1024):  # 1MB chunks
                await buffer.write(content)

        results.append({
            "original_name": file.filename,
            "saved_as": safe_name,
            "status": "uploaded"
        })

    return {"total": len(files), "results": results}


@app.post("/extract/{saved_filename}")
async def extract_text(saved_filename: str):
    file_path = UPLOAD_DIR / saved_filename
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found")

    ext = file_path.suffix.lower()
    try:
        if ext == ".pdf":
            text = extract_pdf_text(str(file_path))
        elif ext == ".epub":
            text = extract_epub_text(str(file_path))
        elif ext == ".txt":
            text = file_path.read_text(encoding="utf-8", errors="replace")
        else:
            raise HTTPException(status_code=400, detail="Extractor not implemented for this format")

        output_path = UPLOAD_DIR / f"{saved_filename}.extracted.txt"
        output_path.write_text(text, encoding="utf-8")

        return {
            "file": saved_filename,
            "char_count": len(text),
            "output_file": output_path.name
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
