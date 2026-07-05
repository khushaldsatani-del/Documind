from sentence_transformers import CrossEncoder


_reranker_model = None


def get_reranker_model():
    global _reranker_model

    if _reranker_model is None:
        _reranker_model = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")

    return _reranker_model


def rerank_chunks(
    query: str,
    chunks: list[dict],
    top_k: int = 5,
):
    if not chunks:
        return []

    model = get_reranker_model()

    pairs = [
        [query, chunk["content"]]
        for chunk in chunks
    ]

    scores = model.predict(pairs)

    scored_chunks = []

    for chunk, score in zip(chunks, scores):
        item = chunk.copy()
        item["rerank_score"] = float(score)
        scored_chunks.append(item)

    scored_chunks.sort(
        key=lambda x: x["rerank_score"],
        reverse=True
    )

    return scored_chunks[:top_k]