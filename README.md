# Document Extraction API using Google LangExtract

A professional FastAPI backend that leverages Google's `langextract` library and Gemini models to extract structured data from multi-page PDF documents.

## Features
- **Multi-page PDF Support**: Automatically extracts text from all pages of a PDF.
- **Instruction-Only Extraction**: Supports zero-shot extraction using natural language prompts without requiring examples.
- **Few-Shot Extraction**: Optionally provide examples to guide the model for better accuracy in complex domains.
- **Interactive Visualization**: Generates HTML visualizations that ground extractions directly in the source text.
- **Optimized for Long Docs**: Utilizes `langextract` optimized strategies for higher recall on extensive text.

## Tech Stack
- **Framework**: FastAPI
- **Extraction Engine**: [Google LangExtract](https://github.com/google/langextract)
- **Model**: Google Gemini (Default: `gemini-3-flash-preview`)
- **PDF Processing**: PyMuPDF (`fitz`)

## Setup

1. **Clone the Repository**:
   ```bash
   git clone https://github.com/Aks396/google-langExtract.git
   cd google-langExtract
   ```

2. **Environment Variables**:
   Create a `.env` file in the root directory:
   ```env
   GEMINI_API_KEY=your_google_gemini_api_key
   ```

3. **Virtual Environment & Install**:
   ```bash
   py -3.13 -m venv venv
   .\venv\Scripts\activate
   pip install -r requirements.txt
   ```

4. **Run the API**:
   ```bash
   python main.py
   ```

## Usage

### Zero-Shot Extraction (No Examples)
Send a `POST` request to `/extract` with just the PDF file and a prompt.

**Form Data:**
- `file`: `your_document.pdf`
- `prompt`: "Extract the total invoice amount and the vendor name."

### Few-Shot Extraction (With Examples)
Providing examples helps map complex attributes correctly.

**Form Data:**
- `file`: `your_document.pdf`
- `prompt`: "Extract the line items."
- `examples_json`:
  ```json
  [
    {
      "text": "Item A: $10. Item B: $20.",
      "extractions": [
        {"extraction_class": "item", "extraction_text": "Item A", "attributes": {"price": "10"}},
        {"extraction_class": "item", "extraction_text": "Item B", "attributes": {"price": "20"}}
      ]
    }
  ]
  ```

## License
Apache License 2.0
