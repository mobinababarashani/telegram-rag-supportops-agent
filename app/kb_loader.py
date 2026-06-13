from pathlib import Path
from typing import TypedDict


def load_markdown_files(knowledge_base_path: str) -> list[Path]:
    path = Path(knowledge_base_path)

    if not path.exists():
        return []

    return list(path.glob("*.md"))


class KnowledgeChunk(TypedDict):
    source: str
    chunk_index: int
    text: str


def split_text_into_chunks(text: str, chunk_size: int = 800) -> list[str]:
    paragraphs = [paragraph.strip() for paragraph in text.split("\n\n")]
    paragraphs = [paragraph for paragraph in paragraphs if paragraph]

    chunks: list[str] = []
    current_chunk = ""

    for paragraph in paragraphs:
        next_chunk = f"{current_chunk}\n\n{paragraph}".strip()

        if len(next_chunk) <= chunk_size:
            current_chunk = next_chunk
            continue

        if current_chunk:
            chunks.append(current_chunk)

        current_chunk = paragraph

    if current_chunk:
        chunks.append(current_chunk)

    return chunks


def load_knowledge_chunks(knowledge_base_path: str) -> list[KnowledgeChunk]:
    chunks: list[KnowledgeChunk] = []

    for markdown_file in load_markdown_files(knowledge_base_path):
        text = markdown_file.read_text(encoding="utf-8")
        source = markdown_file.stem

        for chunk_index, chunk_text in enumerate(split_text_into_chunks(text)):
            chunks.append(
                {
                    "source": source,
                    "chunk_index": chunk_index,
                    "text": chunk_text,
                }
            )

    return chunks
