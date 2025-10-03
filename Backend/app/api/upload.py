from fastapi import APIRouter, UploadFile, File
from app.services.ocr import extract_text_from_file

router = APIRouter()

@router.post("/pdf")
async def upload_pdf(file: UploadFile = File(...)):
    content = await file.read()
    extracted_text = extract_text_from_file(content)
    return {"extracted_text": extracted_text}


