import hashlib, os, tempfile
from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_community.document_loaders import PyPDFLoader
from pydantic import BaseModel


load_dotenv()

store = Chroma(collection_name="docs",persist_directory="chroma_db",
               embedding_function=OpenAIEmbeddings(model="text-embedding-3-small"))

class LLMOutput(BaseModel):
    answer: str
    used_chunks: list[int]

class Source(BaseModel):
    file: str
    page: int

class Answer(BaseModel):
    answer: str
    sources: list[Source]

llm = ChatOpenAI(model="gpt-4o-mini",temperature=0).with_structured_output(LLMOutput)

def index_pdf(data:bytes, filename:str) -> str:
    file_hash = hashlib.sha256(data).hexdigest()
    if store.get(where={'file_hash': file_hash},limit=1)["ids"]:
        return "Already indexed, skipped"

    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as f:
        f.write(data)

    try:
        pages = PyPDFLoader(f.name).load()
    finally:
        os.remove(f.name)

    chunks = RecursiveCharacterTextSplitter(chunk_size=300,chunk_overlap=40).split_documents(pages)
    if not chunks:
        return "No text found in this PDF"

    for c in chunks:
        c.metadata.update(filename=filename, file_hash=file_hash)

    store.add_documents(chunks, ids=[f"{file_hash}-{i}" for i in range(len(chunks))])

    return f"Indexed {len(chunks)} chunks"

def ask(question: str) -> Answer:
    docs = store.similarity_search(question, k=4)
    context = "\n\n".join(f"[{i}] {d.page_content}" for i,d in enumerate(docs))

    out = llm.invoke(
        "Answer only from the context. If the answer is not there, answer "
        "\"I don't know\" and leave used_chunks empty. Otherwise list the "
        f"chunk numbers you used.\n\nContext:\n{context}\n\nQuestion: {question}")

    pairs = {(docs[i].metadata["filename"],docs[i].metadata["page"]+1)
             for i in out.used_chunks
             if 0<=i<len(docs)}
    return Answer(answer=out.answer, sources=[Source(file=f,page=p) for f,p in sorted(pairs)])
