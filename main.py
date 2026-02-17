import os
import shutil
import tempfile
import json
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import HTMLResponse
from dotenv import load_dotenv
import langextract as lx

from models import ExtractionRequest, ExtractionResponse, ExampleData, ExtractionSchema
from extraction import extract_text_from_pdf, run_extraction

load_dotenv()

app = FastAPI(title="Document Extraction API using LangExtract")

# Configure Google API Key
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    print("WARNING: GEMINI_API_KEY not found in environment variables.")

@app.post("/extract", response_model=ExtractionResponse)
async def extract_document(
    file: UploadFile = File(...),
    prompt: str = Form(...),
    examples_json: Optional[str] = Form(None),
    model_id: str = Form("gemini-3-flash-preview"),
    extraction_passes: int = Form(1),
    return_visualization: bool = Form(False)
):
    """
    Extract structured data from a PDF document.
    """
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise HTTPException(status_code=500, detail="Gemini API Key not configured on server.")

    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    examples = []
    if examples_json and examples_json.strip():
        try:
            # Parse examples from JSON string
            examples_data = json.loads(examples_json)
            examples = [ExampleData(**ex) for ex in examples_data]
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Invalid examples JSON: {str(e)}")
    
    request_obj = ExtractionRequest(
        prompt=prompt,
        examples=examples,
        model_id=model_id,
        extraction_passes=extraction_passes
    )

    # Save uploaded file to a temporary location
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        shutil.copyfileobj(file.file, tmp)
        tmp_path = tmp.name

    try:
        # 1. Extract text from PDF
        text = extract_text_from_pdf(tmp_path)
        
        # 2. Run LangExtract
        result = run_extraction(text, request_obj, api_key)
        
        # 3. Format results
        formatted_data = []
        for ext in result.extractions:
            data = {
                "class": ext.extraction_class,
                "text": ext.extraction_text,
                "attributes": ext.attributes,
                "start": None,
                "end": None
            }
            if ext.char_interval:
                data["start"] = getattr(ext.char_interval, "start", None)
                data["end"] = getattr(ext.char_interval, "end", None)
            formatted_data.append(data)

        # 4. Generate Visualization if requested
        visualization_html = None
        if return_visualization:
            from extraction import generate_visualization
            visualization_html = generate_visualization(result)
        
        return ExtractionResponse(
            status="success",
            data=formatted_data,
            visualization_html=visualization_html
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Extraction failed: {str(e)}")
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)

@app.get("/")
async def root():
    return {"message": "Document Extraction API is running. Use /docs for API documentation."}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
