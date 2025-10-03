import os
from openai import OpenAI

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import JSONResponse
#from app.core.openai_client import client  # Adjust the path if needed
#from app.utils.summary_utils import split_medical_summary  # Adjust the path if needed

from fastapi import UploadFile, File
from app.services.ocr import extract_text_from_file

client = OpenAI(
    api_key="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",
    base_url="https://integrate.api.nvidia.com/v1"
)


import re

def split_medical_summary(raw_text: str) -> dict:
    """
    Splits raw OCR medical report text into structured sections.
    Returns a dictionary with fields like patient_info, diagnosis, prescription, etc.
    """

    sections = {
        "patient_info": "",
        "doctor_info": "",
        "date": "",
        "diagnosis": "",
        "prescription": "",
        "notes": "",
        "others": ""
    }

    # Normalize the text
    text = raw_text.strip().replace('\r', '').replace('\t', '')
    lines = [line.strip() for line in text.split('\n') if line.strip()]

    current_section = "others"

    for line in lines:
        l = line.lower()

        # Identify section based on keywords
        if re.search(r"(patient\s*name|age|gender|dob)", l):
            current_section = "patient_info"
        elif re.search(r"(doctor\s*name|dr\.|consultant)", l):
            current_section = "doctor_info"
        elif re.search(r"(date\s*[:\-])", l):
            current_section = "date"
        elif re.search(r"(diagnosis|impression)", l):
            current_section = "diagnosis"
        elif re.search(r"(prescription|rx|medication)", l):
            current_section = "prescription"
        elif re.search(r"(advice|note|observation|recommendation)", l):
            current_section = "notes"

        # Append line to current section
        sections[current_section] += line + "\n"

    # Clean up extra newlines
    for key in sections:
        sections[key] = sections[key].strip()

    return sections


router = APIRouter()

@router.post("/api/analyze")
async def analyze_medical_report(file: UploadFile = File(...)):
    try:
        # Step 1: Extract text via OCR
        content = await file.read()
        extracted_text = extract_text_from_file(content)

        if not extracted_text.strip():
            return JSONResponse(status_code=400, content={"error": "No text found in file"})

        # Step 2: Call AI to summarize
        response = client.chat.completions.create(
            model="microsoft/phi-4-mini-instruct",
            messages=[
                {
                    "role": "user",
                    "content": (
                        "You are a medical assistant AI. Analyze the following medical report and summarize it in 3 parts:\n\n"
                        "1. Diagnosis Summary\n"
                        "2. Risk Factors\n"
                        "3. Suggested Follow-up\n\n"
                        f"Report:\n{extracted_text}"
                    ),
                }
            ],
            temperature=0.2,
            max_tokens=1024,
        )

        raw_text = response.choices[0].message.content or ""
        summary = split_medical_summary(raw_text)

        return {
            "success": True,
            "summary": summary,
            "raw_response": raw_text,
            "extracted_text": extracted_text
        }

    except Exception as e:
        return JSONResponse(status_code=500, content={"error": f"Analysis failed: {str(e)}"})
