from pydantic import BaseModel, Field

class Question(BaseModel):
    question: str
    answer: list[int]

class Source(BaseModel):
    pages: list[int] = Field(default_factory=list)
    headings: list[str] = Field(default_factory=list)
    filename: str
    chunk_index: int

class Answer(BaseModel):
    text: str
    sources: list[Source] = Field(default_factory=list)
    

