# from rag.vector import QdrantStorage


# BATCH_SIZE = 15
# EMBEDDING_DIM = 768
# VECTOR_URL = "http://localhost:6333"
# COLLECTION_NAME = "wiki_docs"
# # from dotenv import load_dotenv

# # load_dotenv()

# storage = QdrantStorage(COLLECTION_NAME, EMBEDDING_DIM, VECTOR_URL)

# data = storage.check_duplicates()

# print(data)



# from qdrant_client import QdrantClient
# from qdrant_client.models import VectorParams, Distance, PointStruct

# class QdrantStorage():
#     def __init__(self, collection_name:str="docs coll", url:str="http://localhost:6333"):
#         self.collection_name = collection_name
#         self.url = url
#         self.client = QdrantClient(url=url, timeout=50)

#         if self.client.collection_exists(collection_name=collection_name):
#             self.client.create_collection(collection_name=collection_name, 
#                                           vectors_config=VectorParams(size=450, distance=Distance.COSINE))

#     def _upsert(self, vectors, paylods):
#         points = [PointStruct(vector=v, payload=p) for v, p in zip(vectors, paylods)]
#         self.client.upsert(collection_name=self.collection_name, points=points)

#     def _delete(self):
#         self.client.delete_collection(collection_name=self.collection_name)

#     def _search(self, query_vector):
#         results = self.client.query_points(
#             collection_name=self.collection_name,
#             query=query_vector,
#             limit=5,
#             with_payload=True
#         )

#         for point in results.points:
#             print(point.payload)

#     def _scroll(self):
#         offset = None
#         while True:
#             records, offset = self.client.scroll(
#                 collection_name=self.collection_name,
#                 limit=100,
#                 offset=offset,
#                 with_payload=["xyz"]
#             )

#             print(records)

#             if offset is None:
#                 break


from docling.document_converter import DocumentConverter, PdfFormatOption
from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import PdfPipelineOptions, TableStructureOptions, TableFormerMode
from docling.chunking import HybridChunker
from docling_core.transforms.chunker.tokenizer.huggingface import HuggingFaceTokenizer
from transformers import AutoTokenizer
from docling_core.types.doc import DoclingDocument

pipelineoption = PdfPipelineOptions(
    do_ocr=False,
    do_table_structure=True,
    do_formula_enrichment=True,
    table_structure_options=TableStructureOptions(
        mode=TableFormerMode.ACCURATE
    )
)


docConverter = DocumentConverter(
    allowed_formats=[InputFormat.PDF],
    format_options={
        InputFormat.PDF: PdfPipelineOptions(pipeline_options=pipelineoption)
    }
)

doc_path = ""

document = docConverter.convert(doc_path)



