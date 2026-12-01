from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from pathlib import Path
from uuid import uuid4
import json
import os

router = APIRouter(prefix="/documents", tags=["Documents"])

UPLOAD_DIR = Path("app/storage/uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

MAX_FILE_SIZE = 7 * 1024 * 1024  # 5 MB
READ_CHUNK_SIZE = 1024 * 1024    # Read 1 MB at a time


@router.post("/upload", status_code=202)
async def upload_document(
    file: UploadFile = File(...),
    chunk_size: int = Form(512),
    chunk_overlap: int = Form(64),
):
    if Path(file.filename or "").suffix.lower() != ".pdf":
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed."
        )

    if not 128 <= chunk_size <= 2048:
        raise HTTPException(
            status_code=400,
            detail="Chunk size must be between 128 and 2048 tokens."
        )

    if chunk_overlap < 0 or chunk_overlap >= chunk_size:
        raise HTTPException(
            status_code=400,
            detail="Chunk overlap must be non-negative and smaller than chunk size."
        )

    document_id = str(uuid4())

    file_path = UPLOAD_DIR / f"{document_id}.pdf"
    temp_path = UPLOAD_DIR / f"{document_id}.tmp"

    total_size = 0
    file_header = b""

    try:
        with open(temp_path, "wb") as output:
            while True:
                contents = await file.read(READ_CHUNK_SIZE)

                if not contents:
                    break

                total_size += len(contents)

                if total_size > MAX_FILE_SIZE:
                    raise HTTPException(
                        status_code=413,
                        detail="File size exceeds the 7 MB limit."
                    )
                if len(file_header) < 1024:
                    remaining = 1024 - len(file_header)
                    file_header += contents[:remaining]

                output.write(contents)

        if b"%PDF-" not in file_header:
            raise HTTPException(
                status_code=400,
                detail="Invalid PDF file."
            )

        os.replace(temp_path, file_path)

        metadata = {
            "document_id": document_id,
            "filename": file.filename,
            "file_size": total_size,
            "chunk_size": chunk_size,
            "chunk_overlap": chunk_overlap,
            "status": "uploaded"
        }

        metadata_path = UPLOAD_DIR / f"{document_id}.json"

        with open(metadata_path, "w") as f:
            json.dump(metadata, f, indent=4)

    

        return {
            "message": "Document uploaded successfully.",
            **metadata
        }

    except Exception:
        temp_path.unlink(missing_ok=True)
        raise

    finally:
        await file.close()

