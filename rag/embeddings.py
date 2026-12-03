from google import genai
from google.genai import types
from google.genai.errors import APIError
import time
from dotenv import load_dotenv
from rag.vector import QdrantStorage

load_dotenv()

BATCH_SIZE = 15
EMBEDDING_DIM = 768
VECTOR_URL = "http://localhost:6333"
COLLECTION_NAME = "wiki_docs"


gclient = genai.Client()

def create_embeddings(text: list[str], task_type: str, max_retries: int = 5) -> list[list[float]]:
    for attempt in range(max_retries):
        try:
            response = gclient.models.embed_content(
                model="gemini-embedding-001",
                contents=text,
                config=types.EmbedContentConfig(
                    task_type=task_type,
                    output_dimensionality=EMBEDDING_DIM
                )
            )
            return [e.values for e in response.embeddings]
        except APIError as e:
            if e.code == 429 and attempt < max_retries - 1:
                wait = 2 ** (attempt + 2) 
                time.sleep(wait)
            else:
                print('APIError in create_embeddings: ', e)
                raise
        except Exception as e:
            print("Exception Error in create_embeddings: ", e)

def query_gpt(query: str, klim: int = 5):
    input1 = [query]
    task_type = "RETRIEVAL_QUERY"

    # print("inside query_gpt\n")
    query_vector = create_embeddings(input1, task_type)
    # storage = QdrantStorage(COLLECTION_NAME, EMBEDDING_DIM, VECTOR_URL)

    # print("query_vector created\n")

    storage = QdrantStorage(COLLECTION_NAME, EMBEDDING_DIM, VECTOR_URL)

    # Step 2: Retrieve relevant chunks
    retrieved = storage.search(
        query_vector[0],
        top_k=klim
    )

    # print("retrieving done\n", retrieved)
    return retrieved



    # Step 3: Generate answer
    # answer = generate_answer(
    #     query,
    #     retrieved["contexts"]
    # )

    # return {
    #     "answer": answer,
    #     "sources": retrieved["sources"]
    # }

    return 



def embedding_caller(chunked_data, storage):
    task_type = "RETRIEVAL_DOCUMENT"
    for i in range(0, len(chunked_data), BATCH_SIZE):
        print(f"embedding for {i} to {i+BATCH_SIZE}\n")
        current_batch = chunked_data[i:i+BATCH_SIZE]
        current_text = [item["text"] for item in current_batch]

        vectors = create_embeddings(current_text, task_type)
        payloads = [{ "text": item["text"], "headings": item["heading"], "filename": item["filename"], "chunk_index": item["chunk_index"] } for item in current_batch]

        storage.upsert(vectors, payloads)




def generate_answer(question, contexts):

    context_text = "\n\n".join(
        [item["text"] for item in contexts]
    )

    prompt = f"""
    You are a helpful assistant. Answer the user's
    question using only the provided context.

    If the answer is not available in the context,
    clearly say that you don't know.

    Context:
    {context_text}

    Question:
    {question}

    Answer:
    """

    response = gclient.models.generate_content(
        model="gemini-3.8-flash",
        contents=prompt
    )

    return response.text


