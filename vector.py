import uuid
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct




class QdrantStorage:
    def __init__(self, collection_name:str, dim:int=768, url:str="http://localhost:6333")->None:
        self.client = QdrantClient(url=url, timeout=30)
        self.collection_name = collection_name

        if self.client.collection_exists(collection_name):
            print(f"{collection_name} collection already exists!")
        else:
            self.client.create_collection(
                collection_name=collection_name,
                vectors_config=VectorParams(size=dim, distance=Distance.COSINE)
            )

    def upsert(self, vectors, payloads):
        points = [PointStruct(id=str(uuid.uuid4()), vector=v, payload=p) for v, p in zip(vectors, payloads)]
        self.client.upsert(self.collection_name, points=points)

    def search(self, query_vector, top_k: int = 2):
        
        results = self.client.query_points(
            collection_name=self.collection_name,
            query=query_vector,
            limit=top_k,
            with_payload=True
        )

        contexts = []
        sources = set()

        print(results)

        for point in results.points:
            payload = point.payload or {}

            text = payload.get("text", "")
            source = payload.get("chunk_index", "")

            if text:
                contexts.append({
                    "text": text,
                    "score": point.score,
                    "source": source
                })

            if source:
                sources.add(source)

        return {
            "contexts": contexts,
            "sources": list(sources)
        }

