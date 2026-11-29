from fastapi import FastAPI
from models.model import Question, Source, Answer
from embeddings import query_gpt

app = FastAPI()


@app.post("/ask")
def ask(request: Question):
    query = request.question
    result = query_gpt(query)

    return result
