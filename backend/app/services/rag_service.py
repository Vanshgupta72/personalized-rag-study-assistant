from typing import Any
import time

from sqlalchemy.orm import Session

from backend.app.services.retrieval_service import search_documents
from backend.app.services.llm_service import generate_answer
from backend.app.services.user_context_service import get_user_context
from backend.app.services.preference_merge_service import merge_preferences
from backend.app.services.rag_prompt_service import build_rag_prompt


def answer_question(
    db: Session,
    user_id: int,
    question: str,
    top_k: int = 3,
    subject_id: int | None = None,
    topic_id: int | None = None,
    conversation_history: list[dict[str, str]] | None = None,
) -> dict[str, Any]:
    """Retrieve study material and generate a personalized answer."""

    _total_start = time.perf_counter()
    _stage_start = time.perf_counter()
    user_context = get_user_context(db=db, user_id=user_id)
    _user_context_seconds = time.perf_counter() - _stage_start

    _stage_start = time.perf_counter()
    user_context["preferences"] = merge_preferences(
        user_context.get("preferences", {}),
        question,
    )
    _preference_seconds = time.perf_counter() - _stage_start

    _stage_start = time.perf_counter()
    retrieved_chunks = search_documents(
        user_id=user_id,
        query=question,
        top_k=top_k,
        subject_id=subject_id,
        topic_id=topic_id,
    )
    _retrieval_seconds = time.perf_counter() - _stage_start

    if not retrieved_chunks:
        print(
            "[RAG PROFILE] "
            f"user_context={_user_context_seconds:.3f}s | "
            f"preferences={_preference_seconds:.3f}s | "
            f"retrieval={_retrieval_seconds:.3f}s | "
            f"chunks=0 | total={time.perf_counter() - _total_start:.3f}s"
        )
        return {
            "answer": "The available study material does not contain enough information to answer this question. Please upload relevant notes or ask about a topic covered in your documents.",
            "sources": [],
        }

    _stage_start = time.perf_counter()
    prompt = build_rag_prompt(
        question=question,
        retrieved_chunks=retrieved_chunks,
        user_context=user_context,
        conversation_history=conversation_history,
    )
    _prompt_seconds = time.perf_counter() - _stage_start

    _stage_start = time.perf_counter()
    answer = generate_answer(
        question=question,
        context=prompt,
        conversation_history=conversation_history,
    )
    _llm_seconds = time.perf_counter() - _stage_start

    print(
        "[RAG PROFILE] "
        f"user_context={_user_context_seconds:.3f}s | "
        f"preferences={_preference_seconds:.3f}s | "
        f"retrieval={_retrieval_seconds:.3f}s | "
        f"prompt={_prompt_seconds:.3f}s | "
        f"llm={_llm_seconds:.3f}s | "
        f"chunks={len(retrieved_chunks)} | "
        f"prompt_chars={len(prompt)} | "
        f"total={time.perf_counter() - _total_start:.3f}s"
    )

    sources = []
    for chunk in retrieved_chunks:
        metadata = chunk.get("metadata", {})
        sources.append(
            {
                "document_id": metadata.get("document_id"),
                "filename": metadata.get("filename"),
                "chunk_index": metadata.get("chunk_index"),
                "subject_id": metadata.get("subject_id"),
                "topic_id": metadata.get("topic_id"),
            }
        )

    return {"answer": answer, "sources": sources}
