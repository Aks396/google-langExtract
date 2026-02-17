from pydantic import BaseModel
from typing import List, Dict, Optional, Any

class ExtractionSchema(BaseModel):
    extraction_class: str
    extraction_text: str
    attributes: Optional[Dict[str, Any]] = None

class ExampleData(BaseModel):
    text: str
    extractions: List[ExtractionSchema]

class ExtractionRequest(BaseModel):
    prompt: str
    examples: List[ExampleData]
    model_id: str = "gemini-2.5-flash"
    extraction_passes: int = 1

class ExtractionResponse(BaseModel):
    status: str
    data: List[Dict[str, Any]]
    visualization_html: Optional[str] = None
