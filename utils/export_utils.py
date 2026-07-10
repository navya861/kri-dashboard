"""
utils/export_utils.py
Turns a dataframe into downloadable bytes for CSV, Excel, and PDF formats.
Each function returns raw bytes so callers can feed them straight into
st.download_button without touching the filesystem.
"""

from __future__ import annotations

import io

import pandas as pd

from config import get_logger

logger = get_logger(__name__)


def to_csv_bytes(df: pd.DataFrame) -> bytes:
    return df.to_csv(index=False).encode("utf-8")


def to_excel_bytes(df: pd.DataFrame, sheet_name: str = "KRI Data") -> bytes:
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name=sheet_name)
        worksheet = writer.sheets[sheet_name]
        for i, col in enumerate(df.columns, start=1):
            max_len = max(df[col].astype(str).map(len).max(), len(col)) + 2
            worksheet.column_dimensions[worksheet.cell(row=1, column=i).column_letter].width = max_len
    return buffer.getvalue()


def to_pdf_bytes(df: pd.DataFrame, title: str = "KRI Report") -> bytes:
    """Render a simple tabular PDF report using fpdf2."""
    from fpdf import FPDF

    pdf = FPDF(orientation="L", unit="mm", format="A4")
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(0, 10, title, ln=True)
    pdf.set_font("Helvetica", "", 8)

    display_df = df.copy()
    if "date" in display_df.columns:
        display_df["date"] = display_df["date"].astype(str)

    columns = list(display_df.columns)
    page_width = pdf.w - 20
    col_width = page_width / max(len(columns), 1)

    pdf.set_font("Helvetica", "B", 8)
    for col in columns:
        pdf.cell(col_width, 7, str(col)[:20], border=1)
    pdf.ln()

    pdf.set_font("Helvetica", "", 7)
    max_rows = 500  # guard against runaway PDFs
    for _, row in display_df.head(max_rows).iterrows():
        for col in columns:
            pdf.cell(col_width, 6, str(row[col])[:20], border=1)
        pdf.ln()

    if len(display_df) > max_rows:
        pdf.ln(4)
        pdf.set_font("Helvetica", "I", 8)
        pdf.cell(0, 6, f"Showing first {max_rows} of {len(display_df)} rows.", ln=True)

    return bytes(pdf.output(dest="S"))
