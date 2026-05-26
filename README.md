# Ind2B Catalog AI Agent Demo

This is a demo application for the Ind2B B2B marketplace. It uses a conversational AI to ingest product catalogues, extract structured data, and prepare products for publishing.

## Prerequisites

- Python 3.9+
- Node.js 16+
- Tesseract OCR (Optional, for image extraction)

## Setup & Run

### 1. Backend

Navigate to the `backend` folder:
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```
The backend API will start at `http://127.0.0.1:8000`.

### 2. Frontend

Open a new terminal and navigate to the `frontend` folder:
```bash
cd frontend
npm install
npm run dev
```
The frontend will start at `http://localhost:5173`.

## Demo Flow

1. **Upload**: Click the Upload Icon in the chat panel and select a file (JSON, Text, or Image).
   - Sample JSON content to try:
     ```json
     {"products": [{"title": "Widget A", "description": "A great widget"}]}
     ```
   - Or a catalogue text file.
2. **Extraction**: The AI will extract products and display them in the Live Preview.
3. **Completion**: The AI will identify missing fields (red text) and ask you for details in the chat.
4. **Interaction**: Reply to the bot to fill in details.
   - Example: "Brand is Acme, Price is 100, SKU is WID-001"
5. **Image Generation**: If an image is missing, click the "AI Generate Image" button or let the bot know.
6. **Publish**: Once all fields are valid, the product card turns Green ("Ready").

## Architecture

- **Backend**: FastAPI, Groq (Llama3), HuggingFace (Image Gen), Pydantic (Validation).
- **Frontend**: React, TypeScript, TailwindCSS, Lucide Icons.
- **State**: In-memory (resets on restart).
