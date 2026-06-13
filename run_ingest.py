from dotenv import load_dotenv


COLLECTION_NAME = "support_knowledge_base"


def main() -> None:
    load_dotenv()

    import chromadb

    from app.config import settings
    from app.embeddings import embed_texts
    from app.kb_loader import load_knowledge_chunks

    chunks = load_knowledge_chunks(settings.knowledge_base_path)

    if not chunks:
        raise RuntimeError(
            "No knowledge base chunks found. Add Markdown files to your knowledge base folder."
        )

    print(f"Chunks loaded: {len(chunks)}")

    texts = [chunk["text"] for chunk in chunks]
    embeddings = embed_texts(texts)

    print(f"Embeddings created: {len(embeddings)}")

    client = chromadb.PersistentClient(path=settings.chroma_db_path)

    existing_collection_names = [
        collection if isinstance(collection, str) else collection.name
        for collection in client.list_collections()
    ]

    if COLLECTION_NAME in existing_collection_names:
        client.delete_collection(name=COLLECTION_NAME)

    collection = client.create_collection(name=COLLECTION_NAME)

    ids = [
        f"{chunk['source']}-{chunk['chunk_index']}"
        for chunk in chunks
    ]
    metadatas = [
        {
            "source": chunk["source"],
            "chunk_index": chunk["chunk_index"],
        }
        for chunk in chunks
    ]

    collection.add(
        ids=ids,
        documents=texts,
        embeddings=embeddings,
        metadatas=metadatas,
    )

    print(f"Chunks stored: {len(chunks)}")


if __name__ == "__main__":
    main()
