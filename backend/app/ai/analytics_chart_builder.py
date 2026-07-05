import os
from uuid import uuid4

import matplotlib.pyplot as plt
import pandas as pd


CHART_OUTPUT_DIR = "generated_charts"


def ensure_chart_directory():
    os.makedirs(CHART_OUTPUT_DIR, exist_ok=True)


def build_chart(
    df: pd.DataFrame,
    chart_type: str,
    x_column: str | None,
    y_column: str,
    title: str = "Analytics Chart",
):
    ensure_chart_directory()

    chart_type = (chart_type or "bar").lower()
    filename = f"chart_{uuid4()}.png"
    file_path = os.path.join(CHART_OUTPUT_DIR, filename)

    plt.figure(figsize=(10, 6))

    if chart_type == "line":
        df.plot(x=x_column, y=y_column, kind="line", marker="o")

    elif chart_type == "bar":
        df.plot(x=x_column, y=y_column, kind="bar")

    elif chart_type == "scatter":
        if not x_column:
            raise ValueError("Scatter chart requires an x_column.")
        df.plot(x=x_column, y=y_column, kind="scatter")

    elif chart_type == "pie":
        if not x_column:
            raise ValueError("Pie chart requires an x_column.")
        df.set_index(x_column)[y_column].plot(kind="pie", autopct="%1.1f%%")
        plt.ylabel("")

    elif chart_type == "histogram":
        df[y_column].plot(kind="hist", bins=10)

    else:
        df.plot(x=x_column, y=y_column, kind="bar")

    plt.title(title)
    plt.xlabel(x_column if x_column else "")
    plt.ylabel(y_column)
    plt.tight_layout()
    plt.savefig(file_path)
    plt.close()

    return file_path