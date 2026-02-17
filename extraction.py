import fitz  # PyMuPDF
import langextract as lx
from typing import List, Optional
import os
import tempfile
from models import ExtractionRequest, ExampleData

def extract_text_from_pdf(pdf_path: str) -> str:
    """Extracts all text from a multi-page PDF."""
    doc = fitz.open(pdf_path)
    text = ""
    for page in doc:
        text += page.get_text()
    doc.close()
    return text

def run_extraction(text: str, request: ExtractionRequest, api_key: str):
    """Runs langextract on the provided text with given prompt and examples."""
    
    # Configure API key in environment for langextract
    os.environ["LANGEXTRACT_API_KEY"] = api_key
    os.environ["GOOGLE_API_KEY"] = api_key

    # Convert request examples to langextract ExampleData objects
    lx_examples = [
        lx.data.ExampleData(
            text=ex.text,
            extractions=[
                lx.data.Extraction(
                    extraction_class=e.extraction_class,
                    extraction_text=e.extraction_text,
                    attributes=e.attributes
                ) for e in ex.extractions
            ]
        ) for ex in request.examples
    ]

    # Perform extraction with multi-page optimizations
    result = lx.extract(
        text_or_documents=text,
        prompt_description=request.prompt,
        examples=lx_examples,
        model_id=request.model_id,
        extraction_passes=request.extraction_passes,
        # Default optimizations for multi-page/long docs
        max_workers=10, 
        max_char_buffer=2000 
    )

    return result

def generate_visualization(result) -> str:
    """Generates an interactive HTML visualization for the extraction result."""
    with tempfile.TemporaryDirectory() as tmp_dir:
        jsonl_path = os.path.join(tmp_dir, "results.jsonl")
        lx.io.save_annotated_documents([result], output_name="results.jsonl", output_dir=tmp_dir)
        html_content = lx.visualize(jsonl_path)
        
        # In newer versions, lx.visualize might return an object with a .data attribute or a string
        if hasattr(html_content, 'data'):
            return html_content.data
        return html_content
