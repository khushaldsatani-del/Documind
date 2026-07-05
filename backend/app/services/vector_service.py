import chromadb

from app.services.embedding_service import create_embedding, create_query_embedding


client = chromadb.PersistentClient(path="vector_store")
collection = client.get_or_create_collection(name="document_chunks")


def safe_metadata_value(value, default=""):
    if value is None:
        return default

    try:
        if hasattr(value, "item"):
            value = value.item()
    except Exception:
        pass

    if isinstance(value, (str, int, float, bool)):
        return value

    return str(value)


def add_chunks_to_vector_store(
    document_id: int,
    chunks: list,
    document_title: str | None = None,
):
    ids = []
    embeddings = []
    documents = []
    metadatas = []

    for index, chunk in enumerate(chunks):
        if isinstance(chunk, dict):
            content = str(chunk.get("content", ""))
            page_number = chunk.get("page_number", -1)
        else:
            content = str(chunk)
            page_number = -1

        if not content.strip():
            continue

        ids.append(f"doc_{int(document_id)}_chunk_{int(index)}")
        embeddings.append(create_embedding(content))
        documents.append(content)

        metadatas.append(
            {
                "document_id": int(document_id),
                "document_title": str(document_title or ""),
                "chunk_index": int(index),
                "page_number": int(page_number) if page_number not in [None, ""] else -1,
            }
        )

    if not ids:
        return

    collection.add(
        ids=ids,
        embeddings=embeddings,
        documents=documents,
        metadatas=metadatas,
    )


def search_similar_chunks(query: str, n_results: int = 5):
    query_embedding = create_query_embedding(query)

    return collection.query(
        query_embeddings=[query_embedding],
        n_results=n_results,
    )


def search_similar_chunks_by_document(
    query: str,
    document_id: int,
    n_results: int = 5,
):
    query_embedding = create_query_embedding(query)

    return collection.query(
        query_embeddings=[query_embedding],
        n_results=n_results,
        where={"document_id": int(document_id)},
    )


def delete_document_vectors(document_id: int):
    results = collection.get(
        where={"document_id": int(document_id)}
    )

    ids = results.get("ids", [])

    if ids:
        collection.delete(ids=ids)