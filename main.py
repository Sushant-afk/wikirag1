from fastapi import FastAPI
from models.model import Question, Source, Answer
from rag.embeddings import query_gpt
from app.routes import document

app = FastAPI()


app.include_router(document.router)


@app.post("/ask")
def ask(request: Question):
    query = request.question
    result = query_gpt(query)

    return result