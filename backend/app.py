from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
import shutil
import pickle

from pypdf import PdfReader
from sentence_transformers import SentenceTransformer
import faiss
import numpy as np

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = "backend/uploads"
VECTOR_DIR = "backend/vectorstore"

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(VECTOR_DIR, exist_ok=True)

print("Loading embedding model...")
embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

print("Loading answer model...")


class Question(BaseModel):
    question: str


def extract_text(pdf_path):
    reader = PdfReader(pdf_path)
    text = ""

    for page in reader.pages:
        content = page.extract_text()
        if content:
            text += content + "\n"

    return text


def chunk_text(text, chunk_size=1000, overlap=200):
    chunks = []
    start = 0

    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]
        chunks.append(chunk)
        start += chunk_size - overlap

    return chunks


@app.get("/")
def home():
    return {"message": "RAG backend running"}


@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):
    file_path = os.path.join(UPLOAD_DIR, file.filename)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    text = extract_text(file_path)
    chunks = chunk_text(text)

    embeddings = embedding_model.encode(chunks)

    dimension = embeddings.shape[1]
    index = faiss.IndexFlatL2(dimension)
    index.add(np.array(embeddings).astype("float32"))

    faiss.write_index(index, os.path.join(VECTOR_DIR, "docs.index"))

    with open(os.path.join(VECTOR_DIR, "chunks.pkl"), "wb") as f:
        pickle.dump(chunks, f)

    return {
        "message": "PDF processed successfully",
        "chunks": len(chunks)
    }


@app.post("/ask")
def ask_question(data: Question):
    question = data.question

    index = faiss.read_index(os.path.join(VECTOR_DIR, "docs.index"))

    with open(os.path.join(VECTOR_DIR, "chunks.pkl"), "rb") as f:
        chunks = pickle.load(f)

    question_embedding = embedding_model.encode([question])

    distances, indices = index.search(
    np.array(question_embedding).astype("float32"),
    10
)

    relevant_chunks = [chunks[i] for i in indices[0]]

    best_answer = relevant_chunks[0] if relevant_chunks else "No answer found"

    return {
        "question": question,
        "answer": best_answer,
        "top_matches": relevant_chunks
    }