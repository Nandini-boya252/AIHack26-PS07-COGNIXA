
from io import BytesIO
import pandas as pd

from reportlab.platypus import (
    SimpleDocTemplate, Table, Paragraph
)
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet


def create_manifest(routes):

    rows = []

    for route in routes:

        for number, stop in enumerate(route["stops"], 1):

            minutes = int(stop["arrival"])

            eta = (
                f"{minutes // 60:02d}:"
                f"{minutes % 60:02d}"
            )

            rows.append({
                "Vehicle": route["vehicle"],
                "Stop": number,
                "Order ID": stop["order_id"],
                "Customer": stop["customer"],
                "ETA": eta,
                "Demand": stop["demand"]
            })

    return pd.DataFrame(rows)


def create_pdf(df):

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4
    )

    styles = getSampleStyleSheet()

    elements = [
        Paragraph(
            "PS-07 Driver Delivery Manifest",
            styles["Title"]
        )
    ]

    table_data = [list(df.columns)]

    for row in df.values.tolist():
        table_data.append(row)

    elements.append(Table(table_data))

    document.build(elements)

    return buffer.getvalue()
