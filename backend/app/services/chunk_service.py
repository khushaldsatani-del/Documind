from langchain_text_splitters import RecursiveCharacterTextSplitter


def split_text_into_chunks(
    text: str,
    chunk_size: int = 1200,
    overlap: int = 250,
):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=overlap,
        separators=[
            "\n\n",
            "\n",
            ". ",
            "! ",
            "? ",
            "; ",
            ", ",
            " ",
            "",
        ],
    )

    chunks = splitter.split_text(text)

    return [chunk.strip() for chunk in chunks if chunk.strip()]

def split_pages_into_chunks(
    pages: list[dict],
    chunk_size: int = 1200,
    overlap: int = 250,
):
    all_chunks = []

    for page in pages:
        page_number = page.get("page_number")
        page_text = page.get("text", "")

        chunks = split_text_into_chunks(
            text=page_text,
            chunk_size=chunk_size,
            overlap=overlap,
        )

        for chunk in chunks:
            all_chunks.append({
                "content": chunk,
                "page_number": page_number,
            })

    return all_chunks