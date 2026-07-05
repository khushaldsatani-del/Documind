from sentence_transformers import SentenceTransformer


_model = None


def get_embedding_model():
    global _model

    if _model is None:
        _model = SentenceTransformer("intfloat/multilingual-e5-base")

    return _model


def create_embedding(text: str):
    text = text.replace("\n", " ").strip() or "empty document"

    model = get_embedding_model()

    return model.encode(
        f"passage: {text}",
        normalize_embeddings=True
    ).tolist()


def create_query_embedding(query: str):
    query = query.replace("\n", " ").strip()

    model = get_embedding_model()

    return model.encode(
        f"query: {query}",
        normalize_embeddings=True
    ).tolist()