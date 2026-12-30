# Chat with your PDF (RAG)

Upload a PDF and ask questions about it. Answers come only from the document and include the file name and page numbers they came from.

## Features

- PDF loading and chunking (1000 characters, 200 overlap)
- Persistent vector store with ChromaDB, including file and page metadata
- Structured answers (Pydantic) with sources
- Says "I don't know" when the document doesn't hold the answer
- Skips files that are already indexed (SHA-256 file hash)
- FastAPI backend with a Streamlit frontend

## Tech stack

Python, LangChain, OpenAI (`gpt-4o-mini`, `text-embedding-3-small`), ChromaDB, FastAPI, Streamlit

## Project structure

```
.
├── rag.py    # indexing and question answering
├── api.py    # FastAPI endpoints
├── app.py    # Streamlit page
├── requirements.txt
└── README.md
```

## Setup

```bash
git clone https://github.com/DtatrariAI/rag_prj1.git
cd rag_prj1
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

Create a `.env` file in the project folder:

```
OPENAI_API_KEY=your_api_key_here
```

## Run

Start the backend and frontend in two terminals:

```bash
uvicorn api:app --reload    # http://localhost:8000
streamlit run app.py        # http://localhost:8501
```

## API

Interactive docs are at `http://localhost:8000/docs`.

| Method | Endpoint  | Input                      | Output                    |
|--------|-----------|----------------------------|---------------------------|
| POST   | `/upload` | PDF file (form field `file`) | Indexing status message |
| POST   | `/ask`    | `{"question": "..."}`      | `answer` and `sources`    |

Example response:

```json
{
  "answer": "The model uses 8 attention heads.",
  "sources": [{"file": "attention.pdf", "page": 5}]
}
```

## Limitations

- All indexed PDFs are searched together
- Scanned PDFs without a text layer are not supported (no OCR)
- No chat history: each question is answered on its own