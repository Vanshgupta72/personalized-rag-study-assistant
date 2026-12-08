from pydantic import BaseModel, Field, field_validator


class ChatRequest(BaseModel):
    # Keep user input bounded so a single request cannot create an
    # unexpectedly large prompt or retrieval workload.
    question: str = Field(min_length=1, max_length=10_000)
    top_k: int = Field(default=3, ge=1, le=10, strict=True)
    conversation_id: int | None = Field(default=None, gt=0, strict=True)
    subject_id: int | None = Field(default=None, gt=0, strict=True)
    topic_id: int | None = Field(default=None, gt=0, strict=True)

    @field_validator("question")
    @classmethod
    def question_must_not_be_blank(cls, value: str) -> str:
        # Reject whitespace-only prompts and normalize harmless outer spaces.
        value = value.strip()
        if not value:
            raise ValueError("Question must not be blank.")
        return value


class ChatResponse(BaseModel):
    conversation_id: int
    answer: str
    sources: list
