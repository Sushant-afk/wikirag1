from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()

gclient = genai.Client()

# contents = [
#     "ronaldo is a footballer",
#     "football is famous sports",
#     "universe is expanding"
# ]


# response = gclient.models.embed_content(
#     model="gemini-embedding-001",
#     contents=contents,
#     config=types.EmbedContentConfig(
#         task_type="RETRIEVAL_DOCUMENT",
#         output_dimensionality=5
#     )
# )

# print(response.embeddings)

gclient.models.generate_content(
        model="gemini-3.8-flash",
        contents="say something"
)

