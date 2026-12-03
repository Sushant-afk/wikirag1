from fastapi import FastAPI
from models.model import Question, Source, Answer
from rag.embeddings import query_gpt
from app.routes import document
from typing import List

app = FastAPI()


app.include_router(document.router)


# questions = [
    # {
    #     "question": "What is the full name of the football player, and what is his date and place of birth?",
    #     "answer": [1, 3]
    # },
    # {
    #     "question": "Which football clubs has this player represented throughout his professional career?",
    #     "answer": []
    # },
    # {
    #     "question": "How has been his performances in EURO's?",
    #     "answer": [2,24,25,26,64,65,72,73]
    # },
    # {
    #     "question": "What is the player's playing position and preferred foot, also how is playing style changed in his career?",
    #     "answer": [28, 29, 30]
    # },
    # {
    #     "question": "Who has been ronaldo's toughest competitor?",
    #     "answer": [34,35]
    # },
    # {
    #     "question": "How many goals and appearances have ronaldo made in Manchested United and Al-Nassr clubs?",
    #     "answer": [49,50,51,56,57]
    # }
# ]



@app.post("/ask")
def ask(request: List[Question]):

    response = []
    # print(request)

    for i, item in enumerate(request):
        query = item.question
        result_chunks = query_gpt(query, 5)
        # if i == 0:
            # print(type(result_chunks["sources"]))
        # print(result_chunks)
        rag_output = []
        rag_output = result_chunks["sources"]
        possible_outputs = item.answer

        recall_accuracy = []
        curr = 0

        acc_point = 100 if len(item.answer) == 0 else (100/len(item.answer))

        for r in rag_output:
            print(r, possible_outputs)
            if r in possible_outputs:
                curr += acc_point

        recall_accuracy.append(f"{curr}%")

        response.append({
            # **item.model_dump(),
            "rag_output": rag_output,
            "possible_outputs": possible_outputs,
            "recall_accuracy": recall_accuracy
            # "texts": result_chunks
        })


    return response