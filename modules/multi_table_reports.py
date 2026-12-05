
from io import BytesIO
import pandas as pd

from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet


def create_multi_table_excel_report(tables, relationships=None):

    buffer = BytesIO()

    overview = []

    with pd.ExcelWriter(
        buffer,
        engine="xlsxwriter"
    ) as writer:

        for table_name, df in tables.items():

            sheet_name = table_name[:31]

            df.to_excel(
                writer,
                sheet_name=sheet_name,
                index=False
            )

            overview.append({
                "Table": table_name,
                "Rows": len(df),
                "Columns": len(df.columns),
                "Missing Values": int(df.isna().sum().sum()),
                "Duplicate Rows": int(df.duplicated().sum())
            })

        pd.DataFrame(overview).to_excel(
            writer,
            sheet_name="Overview",
            index=False
        )

        relationship_rows = []

        for rel in relationships or []:

            relationship_rows.append({
                "Source Table": rel.get("source_table"),
                "Source Column": rel.get("source_column"),
                "Target Table": rel.get("target_table"),
                "Target Column": rel.get("target_column"),
                "Match Percentage": rel.get("match_percentage"),
                "Type": rel.get("relationship_type")
            })

        pd.DataFrame(relationship_rows).to_excel(
            writer,
            sheet_name="Relationships",
            index=False
        )

    buffer.seek(0)
    return buffer.getvalue()


def create_multi_table_pdf_report(tables, relationships=None):

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4
    )

    styles = getSampleStyleSheet()
    story = []

    story.append(
        Paragraph("Multi-Table Business Analysis Report", styles["Title"])
    )

    story.append(Spacer(1, 20))

    story.append(
        Paragraph("Dataset Overview", styles["Heading2"])
    )

    overview_data = [
        ["Table", "Rows", "Columns", "Missing", "Duplicates"]
    ]

    for table_name, df in tables.items():

        overview_data.append([
            str(table_name),
            str(len(df)),
            str(len(df.columns)),
            str(int(df.isna().sum().sum())),
            str(int(df.duplicated().sum()))
        ])

    overview_table = Table(
        overview_data,
        repeatRows=1
    )

    overview_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.lightblue),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE")
        ])
    )

    story.append(overview_table)
    story.append(Spacer(1, 20))

    story.append(
        Paragraph("Table Details", styles["Heading2"])
    )

    for table_name, df in tables.items():

        story.append(
            Paragraph(str(table_name), styles["Heading3"])
        )

        details = [
            ["Metric", "Value"],
            ["Rows", str(len(df))],
            ["Columns", str(len(df.columns))],
            ["Missing Values", str(int(df.isna().sum().sum()))],
            ["Duplicate Rows", str(int(df.duplicated().sum()))]
        ]

        detail_table = Table(details)

        detail_table.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("FONTSIZE", (0, 0), (-1, -1), 9)
            ])
        )

        story.append(detail_table)
        story.append(Spacer(1, 12))

    story.append(
        Paragraph("Confirmed Relationships", styles["Heading2"])
    )

    if relationships:

        for rel in relationships:

            relationship_text = (
                f"{rel.get('source_table')}."
                f"{rel.get('source_column')} → "
                f"{rel.get('target_table')}."
                f"{rel.get('target_column')}"
            )

            story.append(
                Paragraph(relationship_text, styles["BodyText"])
            )

    else:

        story.append(
            Paragraph("No confirmed relationships.", styles["BodyText"])
        )

    document.build(story)

    buffer.seek(0)
    return buffer.getvalue()
