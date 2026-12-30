from fastapi import FastAPI, UploadFile
from pydantic import BaseModel
from rag import ask, Answer, index_pdf

app = FastAPI()

class Question(BaseModel):
    question: str

@app.post("/upload")
def upload(file: UploadFile):
    return {"message":index_pdf(data=file.file.read(), filename=file.filename)}

@app.post("/ask", response_model=Answer)
def ask_question(q: Question):
    return ask(q.question)