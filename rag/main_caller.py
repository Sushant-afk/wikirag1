from rag.bigchunker import parse_chunk
from rag.vector import QdrantStorage
from rag.embeddings import embedding_caller, query_gpt


PDF_PATH = './input_docs/Cristiano_Ronaldo.pdf'
OUTPUT_PATH = 'doclingdocs'
CHUNK_TOKEN_LIMIT = 600
EMBEDDING_DIM = 768
VECTOR_URL = "http://localhost:6333"
COLLECTION_NAME = "wiki_docs"




def main():
    chunked_data = parse_chunk()
    print("main() parse_chunk executed\n")
    storage = QdrantStorage(COLLECTION_NAME, EMBEDDING_DIM, VECTOR_URL)
    print("storage created\n")
    embedding_caller(chunked_data, storage)

    # final_response = query_gpt("What is ?", storage)
    # print(final_response)
    
    pass
    
    

if __name__ == '__main__':
    main()
