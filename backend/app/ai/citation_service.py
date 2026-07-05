def build_citations_from_sources(sources: list[dict] | None):
    if not sources:
        return []

    citations = []

    for source in sources:
        preview = source.get("preview") or ""

        citations.append(
            {
                "document_id": source.get("document_id"),
                "document_title": source.get("document_title"),
                "page_number": source.get("page_number"),
                "chunk_index": source.get("chunk_index"),
                "source_type": source.get("source"),
                "quote": preview[:300],
            }
        )

    return citations