import pandas as pd


def load_document_as_dataframe(file_path: str, file_type: str):
    file_type = file_type.lower()

    if file_type == "csv":
        return pd.read_csv(file_path)

    if file_type in ["xlsx", "xls"]:
        return pd.read_excel(file_path)

    return None


def make_source(document, preview: str):
    return [{
        "document_id": document.id,
        "document_title": document.title,
        "page_number": None,
        "chunk_index": None,
        "preview": preview,
    }]


def normalize_column(df: pd.DataFrame, column_name: str | None):
    if not column_name:
        return None

    for col in df.columns:
        if str(col).lower() == str(column_name).lower():
            return col

    return None


def first_numeric_column(df: pd.DataFrame):
    numeric_cols = df.select_dtypes(include="number").columns.tolist()
    return numeric_cols[0] if numeric_cols else None


def format_rows(df: pd.DataFrame, max_rows: int = 10):
    if df.empty:
        return "No matching rows found."

    return df.head(max_rows).to_markdown(index=False)