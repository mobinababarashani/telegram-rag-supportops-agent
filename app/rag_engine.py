from typing import Any

import chromadb
from openai import OpenAI

from app.classifier import classify_category, detect_urgency
from app.config import settings
from app.embeddings import embed_query
from app.schemas import SupportAnswerResponse


COLLECTION_NAME = "support_knowledge_base"
MISSING_KNOWLEDGE_ANSWER = (
    "I couldn't find this information in the knowledge base. "
    "I will escalate this to human support."
)
SYSTEM_PROMPT = (
    "You are a customer support assistant. Answer only using the provided "
    "knowledge base context. If the knowledge base says escalation is required, "
    "say: I will escalate this request to human support. Do not tell the user "
    "to escalate the request themselves. If the answer is not available in the "
    "context, say exactly: I couldn't find this information in the knowledge "
    "base. I will escalate this to human support. Do not invent policies, "
    "prices, discounts, timelines, or availability."
)
POLICY_ESCALATION_PHRASES = [
    "must be escalated",
    "should be escalated",
    "need to escalate",
    "needs to be escalated",
    "escalate the request",
    "escalate this request",
    "escalated to human support",
    "escalate to human support",
    "human support",
    "technical support immediately",
]


def distance_to_confidence(distance: float) -> float:
    confidence = 1 / (1 + distance)
    return max(0.0, min(1.0, confidence))


def answer_indicates_policy_escalation(answer: str) -> bool:
    normalized_answer = answer.lower()
    return any(phrase in normalized_answer for phrase in POLICY_ESCALATION_PHRASES)


def get_support_collection() -> Any | None:
    client = chromadb.PersistentClient(path=settings.chroma_db_path)

    try:
        return client.get_collection(name=COLLECTION_NAME)
    except Exception:
        return None


def get_sources(metadatas: list[dict[str, Any]]) -> list[str]:
    sources: list[str] = []

    for metadata in metadatas:
        source = str(metadata.get("source", ""))

        if source and source not in sources:
            sources.append(source)

    return sources


def answer_with_chat_model(message: str, context: list[str]) -> str:
    client = OpenAI(
        base_url=settings.openrouter_base_url,
        api_key=settings.openrouter_api_key,
    )

    context_text = "\n\n---\n\n".join(context)
    user_prompt = f"Knowledge base context:\n{context_text}\n\nUser question:\n{message}"

    response = client.chat.completions.create(
        model=settings.openrouter_chat_model,
        temperature=0,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
    )

    answer = response.choices[0].message.content
    return answer or MISSING_KNOWLEDGE_ANSWER


def generate_support_answer(user_id: str, message: str) -> SupportAnswerResponse:
    category = classify_category(message)
    urgency = detect_urgency(message, category)

    query_embedding = embed_query(message)
    collection = get_support_collection()

    if collection is None:
        return SupportAnswerResponse(
            answer=MISSING_KNOWLEDGE_ANSWER,
            confidence=0.0,
            category=category,
            urgency=urgency,
            should_escalate=True,
            sources=[],
            retrieved_context=[],
            support_status="escalated_missing_knowledge",
        )

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=settings.rag_top_k,
        include=["documents", "distances", "metadatas"],
    )

    documents = results.get("documents", [[]])[0]
    distances = results.get("distances", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]

    if not documents or not distances:
        return SupportAnswerResponse(
            answer=MISSING_KNOWLEDGE_ANSWER,
            confidence=0.0,
            category=category,
            urgency=urgency,
            should_escalate=True,
            sources=[],
            retrieved_context=[],
            support_status="escalated_missing_knowledge",
        )

    confidence = distance_to_confidence(float(distances[0]))
    sources = get_sources(metadatas)

    if confidence < settings.rag_min_confidence:
        return SupportAnswerResponse(
            answer=MISSING_KNOWLEDGE_ANSWER,
            confidence=confidence,
            category=category,
            urgency=urgency,
            should_escalate=True,
            sources=[],
            retrieved_context=[],
            support_status="escalated_low_confidence",
        )

    answer = answer_with_chat_model(message=message, context=documents)
    normalized_answer = answer.lower()

    missing_knowledge = (
        "couldn't find this information" in normalized_answer
        or "escalate this to human support" in normalized_answer
    )
    policy_required_escalation = answer_indicates_policy_escalation(answer)

    if missing_knowledge:
        should_escalate = True
        support_status = "escalated_missing_knowledge"
    elif policy_required_escalation:
        should_escalate = True
        support_status = "escalated_policy_required"
    else:
        should_escalate = False
        support_status = "answered"

    return SupportAnswerResponse(
        answer=answer,
        confidence=confidence,
        category=category,
        urgency=urgency,
        should_escalate=should_escalate,
        sources=sources,
        retrieved_context=documents,
        support_status=support_status,
    )
