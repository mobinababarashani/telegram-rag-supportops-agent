import requests

from app.config import settings


def embed_texts(texts: list[str]) -> list[list[float]]:
    if not settings.openrouter_api_key:
        raise RuntimeError("OPENROUTER_API_KEY is missing. Add it to your .env file.")

    response = requests.post(
        f"{settings.openrouter_base_url}/embeddings",
        headers={
            "Authorization": f"Bearer {settings.openrouter_api_key}",
            "Content-Type": "application/json",
        },
        json={
            "model": settings.openrouter_embedding_model,
            "input": texts,
        },
        timeout=30,
    )

    if not response.ok:
        raise RuntimeError(
            f"OpenRouter embeddings request failed with status "
            f"{response.status_code}: {response.text}"
        )

    response_data = response.json()
    return [item["embedding"] for item in response_data["data"]]


def embed_query(text: str) -> list[float]:
    embeddings = embed_texts([text])
    return embeddings[0]
