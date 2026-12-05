
# from io import BytesIO
# import re

# import numpy as np
# import pandas as pd


# def _safe_sheet_name(name, used_names):
#     """Create a valid, unique Excel worksheet name."""
#     cleaned = re.sub(r"[\[\]:*?/\\]", "_", str(name)).strip()
#     cleaned = cleaned[:31] or "Dataset"

#     candidate = cleaned
#     counter = 1

#     while candidate in used_names:
#         suffix = f"_{counter}"
#         candidate = cleaned[:31 - len(suffix)] + suffix
#         counter += 1

#     used_names.add(candidate)
#     return candidate


# def _column_profile(df):
#     """Build a column-wise data quality profile."""
#     total_rows = len(df)
#     records = []

#     for column in df.columns:
#         series = df[column]
#         missing_count = int(series.isna().sum())
#         unique_count = int(series.nunique(dropna=True))

#         records.append({
#             "Column": str(column),
#             "Data Type": str(series.dtype),
#             "Missing Count": missing_count,
#             "Missing %": round(
#                 missing_count / total_rows * 100, 2
#             ) if total_rows else 0,
#             "Unique Values": unique_count,
#             "Duplicate Values": (
#                 total_rows - unique_count - missing_count
#             ),
#         })

#     return pd.DataFrame(records)


# def _dataset_summary(df, table_name):
#     total_cells = int(df.shape[0] * df.shape[1])
#     missing_cells = int(df.isna().sum().sum())

#     return {
#         "Table": str(table_name),
#         "Rows": int(df.shape[0]),
#         "Columns": int(df.shape[1]),
#         "Missing Cells": missing_cells,
#         "Missing %": round(
#             missing_cells / total_cells * 100, 2
#         ) if total_cells else 0,
#         "Duplicate Rows": int(df.duplicated().sum()),
#         "Memory Usage (KB)": round(
#             df.memory_usage(deep=True).sum() / 1024, 2
#         ),
#     }


# def build_report_data(tables):
#     """Prepare verified summaries and profiles for all tables."""
#     if not isinstance(tables, dict) or not tables:
#         raise ValueError("No tables available for reporting.")

#     summaries = []
#     profiles = {}
#     previews = {}

#     for table_name, df in tables.items():
#         if not isinstance(df, pd.DataFrame):
#             continue

#         summaries.append(_dataset_summary(df, table_name))
#         profiles[str(table_name)] = _column_profile(df)
#         previews[str(table_name)] = df.head(100).copy()

#     if not summaries:
#         raise ValueError("No valid DataFrame found in the tables.")

#     return {
#         "summary": pd.DataFrame(summaries),
#         "profiles": profiles,
#         "previews": previews,
#     }


# def generate_excel_report(
#     tables,
#     report_title="AI Excel Analyst - Data Analysis Report"
# ):
#     """Return a multi-sheet Excel report as bytes."""
#     report_data = build_report_data(tables)
#     output = BytesIO()
#     used_names = set()

#     with pd.ExcelWriter(output, engine="openpyxl") as writer:
#         summary_sheet = _safe_sheet_name("Report Summary", used_names)
#         report_data["summary"].to_excel(
#             writer, sheet_name=summary_sheet, index=False, startrow=3
#         )

#         ws = writer.sheets[summary_sheet]
#         ws["A1"] = report_title
#         ws["A2"] = "Automatically generated dataset report"

#         for table_name, profile in report_data["profiles"].items():
#             sheet_name = _safe_sheet_name(
#                 f"{table_name}_Profile", used_names
#             )
#             profile.to_excel(writer, sheet_name=sheet_name, index=False)

#         for table_name, preview in report_data["previews"].items():
#             sheet_name = _safe_sheet_name(
#                 f"{table_name}_Preview", used_names
#             )
#             preview.to_excel(writer, sheet_name=sheet_name, index=False)

#     output.seek(0)
#     return output.getvalue()


# def generate_pdf_report(
#     tables,
#     report_title="AI Excel Analyst - Data Analysis Report"
# ):
#     """Return a professional PDF report as bytes."""
#     from reportlab.lib import colors
#     from reportlab.lib.enums import TA_CENTER
#     from reportlab.lib.pagesizes import A4, landscape
#     from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
#     from reportlab.lib.units import mm
#     from reportlab.platypus import (
#         SimpleDocTemplate,
#         Paragraph,
#         Spacer,
#         Table,
#         TableStyle,
#         PageBreak,
#     )

#     report_data = build_report_data(tables)
#     output = BytesIO()

#     doc = SimpleDocTemplate(
#         output,
#         pagesize=landscape(A4),
#         rightMargin=15 * mm,
#         leftMargin=15 * mm,
#         topMargin=15 * mm,
#         bottomMargin=15 * mm,
#     )

#     styles = getSampleStyleSheet()
#     title_style = ParagraphStyle(
#         "ReportTitle",
#         parent=styles["Title"],
#         alignment=TA_CENTER,
#         fontSize=18,
#         spaceAfter=8,
#     )

#     story = [
#         Paragraph(report_title, title_style),
#         Paragraph(
#             "Dataset overview and data quality report",
#             styles["Normal"],
#         ),
#         Spacer(1, 8 * mm),
#         Paragraph("1. Executive Summary", styles["Heading1"]),
#     ]

#     summary = report_data["summary"]
#     summary_data = [summary.columns.tolist()]

#     for row in summary.itertuples(index=False, name=None):
#         summary_data.append([str(value) for value in row])

#     summary_table = Table(
#         summary_data,
#         repeatRows=1,
#         hAlign="LEFT",
#     )
#     summary_table.setStyle(TableStyle([
#         ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#243B53")),
#         ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
#         ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
#         ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
#         ("FONTSIZE", (0, 0), (-1, -1), 7),
#         ("PADDING", (0, 0), (-1, -1), 5),
#         ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
#     ]))
#     story.append(summary_table)

#     story.append(Spacer(1, 8 * mm))
#     story.append(Paragraph("2. Table-wise Data Quality", styles["Heading1"]))

#     for table_name, profile in report_data["profiles"].items():
#         story.append(Paragraph(
#             f"Table: {table_name}",
#             styles["Heading2"],
#         ))

#         if profile.empty:
#             story.append(Paragraph(
#                 "This table has no columns to profile.",
#                 styles["Normal"],
#             ))
#             continue

#         profile_data = [profile.columns.tolist()]
#         for row in profile.itertuples(index=False, name=None):
#             profile_data.append([str(value) for value in row])

#         profile_table = Table(
#             profile_data,
#             repeatRows=1,
#             hAlign="LEFT",
#         )
#         profile_table.setStyle(TableStyle([
#             ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#486581")),
#             ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
#             ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
#             ("GRID", (0, 0), (-1, -1), 0.35, colors.grey),
#             ("FONTSIZE", (0, 0), (-1, -1), 7),
#             ("PADDING", (0, 0), (-1, -1), 4),
#             ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
#         ]))
#         story.append(profile_table)
#         story.append(Spacer(1, 6 * mm))

#     story.append(Paragraph("3. Report Notes", styles["Heading1"]))
#     story.append(Paragraph(
#         "This report contains descriptive statistics calculated "
#         "directly from the supplied DataFrames. The preview sheets "
#         "in the Excel report contain up to the first 100 rows per table. "
#         "Missing-value percentages are calculated across all cells. "
#         "Duplicate rows are counted using exact full-row matches.",
#         styles["Normal"],
#     ))

#     doc.build(story)
#     output.seek(0)
#     return output.getvalue()




from io import BytesIO
import re
from xml.sax.saxutils import escape

import numpy as np
import pandas as pd


# --------------------------------------------------
# 1. EXCEL SHEET NAME
# --------------------------------------------------

def _safe_sheet_name(name, used_names):
    """Create a valid, unique Excel worksheet name."""

    cleaned = re.sub(r"[\[\]:*?/\\]", "_", str(name)).strip()
    cleaned = cleaned[:31] or "Dataset"

    candidate = cleaned
    counter = 1

    while candidate in used_names:
        suffix = f"_{counter}"
        candidate = cleaned[:31 - len(suffix)] + suffix
        counter += 1

    used_names.add(candidate)
    return candidate


# --------------------------------------------------
# 2. COLUMN-WISE DATA QUALITY PROFILE
# --------------------------------------------------

def _column_profile(df):
    """Build a column-wise data quality profile."""

    total_rows = len(df)
    records = []

    for column in df.columns:
        series = df[column]

        missing_count = int(series.isna().sum())
        unique_count = int(series.nunique(dropna=True))

        records.append({
            "Column": str(column),
            "Data Type": str(series.dtype),
            "Missing Count": missing_count,
            "Missing %": round(
                missing_count / total_rows * 100, 2
            ) if total_rows else 0,
            "Unique Values": unique_count,
            "Duplicate Values": max(
                0, total_rows - unique_count - missing_count
            ),
        })

    return pd.DataFrame(records)


# --------------------------------------------------
# 3. DATASET SUMMARY
# --------------------------------------------------

def _dataset_summary(df, table_name):

    total_cells = int(df.shape[0] * df.shape[1])
    missing_cells = int(df.isna().sum().sum())

    return {
        "Table": str(table_name),
        "Rows": int(df.shape[0]),
        "Columns": int(df.shape[1]),
        "Missing Cells": missing_cells,
        "Missing %": round(
            missing_cells / total_cells * 100, 2
        ) if total_cells else 0,
        "Duplicate Rows": int(df.duplicated().sum()),
        "Memory Usage (KB)": round(
            df.memory_usage(deep=True).sum() / 1024, 2
        ),
    }


# --------------------------------------------------
# 4. NUMERIC ANALYSIS
# --------------------------------------------------

def _numeric_analysis(df, table_name):

    numeric_df = df.select_dtypes(include=np.number)

    records = []

    for column in numeric_df.columns:

        series = numeric_df[column].dropna()

        if series.empty:
            continue

        records.append({
            "Table": str(table_name),
            "Column": str(column),
            "Count": int(series.count()),
            "Mean": round(float(series.mean()), 2),
            "Median": round(float(series.median()), 2),
            "Std Dev": round(float(series.std()), 2),
            "Minimum": round(float(series.min()), 2),
            "Maximum": round(float(series.max()), 2),
        })

    return pd.DataFrame(records)


# --------------------------------------------------
# 5. CATEGORICAL ANALYSIS
# --------------------------------------------------

def _categorical_analysis(df, table_name, top_n=5):

    categorical_df = df.select_dtypes(
        include=["object", "category", "bool", "string"]
    )

    records = []

    for column in categorical_df.columns:

        series = categorical_df[column].dropna()

        if series.empty:
            continue

        value_counts = series.value_counts().head(top_n)

        for value, count in value_counts.items():

            records.append({
                "Table": str(table_name),
                "Column": str(column),
                "Value": str(value),
                "Count": int(count),
                "Percentage": round(
                    count / len(series) * 100, 2
                ),
            })

    return pd.DataFrame(records)


# --------------------------------------------------
# 6. RELATIONSHIP REPORT DATA
# --------------------------------------------------

def _relationship_analysis(relationships):

    columns = [
        "Source Table",
        "Source Column",
        "Target Table",
        "Target Column",
        "Match Percentage",
        "Relationship Type",
    ]

    records = []

    for rel in relationships or []:

        records.append({
            "Source Table": rel.get("source_table"),
            "Source Column": rel.get("source_column"),
            "Target Table": rel.get("target_table"),
            "Target Column": rel.get("target_column"),
            "Match Percentage": rel.get("match_percentage"),
            "Relationship Type": rel.get("relationship_type"),
        })

    return pd.DataFrame(records, columns=columns)


# --------------------------------------------------
# 7. BUILD COMPLETE REPORT DATA
# --------------------------------------------------

def build_report_data(tables, relationships=None):
    """Prepare summaries, profiles and analysis for all tables."""

    if not isinstance(tables, dict) or not tables:
        raise ValueError("No tables available for reporting.")

    valid_tables = {
        name: df
        for name, df in tables.items()
        if isinstance(df, pd.DataFrame)
    }

    if not valid_tables:
        raise ValueError("No valid DataFrame found in the tables.")

    summaries = []
    profiles = {}
    previews = {}
    numeric_analysis = {}
    categorical_analysis = {}

    for table_name, df in valid_tables.items():

        name = str(table_name)

        summaries.append(_dataset_summary(df, name))

        profiles[name] = _column_profile(df)

        previews[name] = df.head(100).copy()

        numeric_analysis[name] = _numeric_analysis(
            df, name
        )

        categorical_analysis[name] = _categorical_analysis(
            df, name
        )

    return {
        "summary": pd.DataFrame(summaries),
        "profiles": profiles,
        "previews": previews,
        "numeric_analysis": numeric_analysis,
        "categorical_analysis": categorical_analysis,
        "relationships": _relationship_analysis(relationships),
    }


# --------------------------------------------------
# 8. EXCEL REPORT GENERATOR
# --------------------------------------------------

def generate_excel_report(
    tables,
    report_title="AI Excel Analyst - Data Analysis Report",
    relationships=None,
):
    """Generate a complete multi-table Excel report."""

    report_data = build_report_data(tables, relationships)

    output = BytesIO()
    used_names = set()

    with pd.ExcelWriter(output, engine="openpyxl") as writer:

        # Executive Summary
        summary_sheet = _safe_sheet_name(
            "Report Summary", used_names
        )

        report_data["summary"].to_excel(
            writer,
            sheet_name=summary_sheet,
            index=False,
            startrow=3,
        )

        ws = writer.sheets[summary_sheet]
        ws["A1"] = report_title
        ws["A2"] = "Automatically generated analysis report"

        # Column Profiles
        for table_name, profile in report_data["profiles"].items():

            sheet_name = _safe_sheet_name(
                f"{table_name}_Profile", used_names
            )

            profile.to_excel(
                writer,
                sheet_name=sheet_name,
                index=False,
            )

        # Numeric Analysis
        for table_name, analysis in report_data[
            "numeric_analysis"
        ].items():

            sheet_name = _safe_sheet_name(
                f"{table_name}_Numeric", used_names
            )

            analysis.to_excel(
                writer,
                sheet_name=sheet_name,
                index=False,
            )

        # Categorical Analysis
        for table_name, analysis in report_data[
            "categorical_analysis"
        ].items():

            sheet_name = _safe_sheet_name(
                f"{table_name}_Category", used_names
            )

            analysis.to_excel(
                writer,
                sheet_name=sheet_name,
                index=False,
            )

        # Dataset Preview
        for table_name, preview in report_data["previews"].items():

            sheet_name = _safe_sheet_name(
                f"{table_name}_Preview", used_names
            )

            preview.to_excel(
                writer,
                sheet_name=sheet_name,
                index=False,
            )

        # Confirmed Relationships
        relationship_sheet = _safe_sheet_name(
            "Relationships", used_names
        )

        report_data["relationships"].to_excel(
            writer,
            sheet_name=relationship_sheet,
            index=False,
        )

    output.seek(0)
    return output.getvalue()


# --------------------------------------------------
# 9. PDF TABLE HELPER
# --------------------------------------------------

def _pdf_dataframe_table(df, colors, Table, TableStyle):

    if df is None or df.empty:
        return None

    data = [
        [str(column) for column in df.columns]
    ]

    for row in df.itertuples(index=False, name=None):
        data.append([
            str(value) if pd.notna(value) else ""
            for value in row
        ])

    result = Table(
        data,
        repeatRows=1,
        hAlign="LEFT",
    )

    result.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#243B53")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
        ("FONTSIZE", (0, 0), (-1, -1), 7),
        ("PADDING", (0, 0), (-1, -1), 4),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))

    return result


# --------------------------------------------------
# 10. PDF REPORT GENERATOR
# --------------------------------------------------

def generate_pdf_report(
    tables,
    report_title="AI Excel Analyst - Data Analysis Report",
    relationships=None,
):
    """Generate a complete multi-table PDF report."""

    from reportlab.lib import colors
    from reportlab.lib.enums import TA_CENTER
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib.styles import (
        getSampleStyleSheet,
        ParagraphStyle,
    )
    from reportlab.lib.units import mm
    from reportlab.platypus import (
        SimpleDocTemplate,
        Paragraph,
        Spacer,
        Table,
        TableStyle,
    )

    report_data = build_report_data(tables, relationships)

    output = BytesIO()

    doc = SimpleDocTemplate(
        output,
        pagesize=landscape(A4),
        rightMargin=15 * mm,
        leftMargin=15 * mm,
        topMargin=15 * mm,
        bottomMargin=15 * mm,
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        alignment=TA_CENTER,
        fontSize=18,
        spaceAfter=8,
    )

    story = [
        Paragraph(escape(str(report_title)), title_style),
        Paragraph(
            "Dataset overview, quality and business analysis",
            styles["Normal"],
        ),
        Spacer(1, 8 * mm),
        Paragraph("1. Executive Summary", styles["Heading1"]),
    ]

    # Executive Summary
    summary_table = _pdf_dataframe_table(
        report_data["summary"], colors, Table, TableStyle
    )

    if summary_table:
        story.append(summary_table)

    # Table-wise Data Quality
    story.append(Spacer(1, 8 * mm))
    story.append(
        Paragraph("2. Table-wise Data Quality", styles["Heading1"])
    )

    for table_name, profile in report_data["profiles"].items():

        story.append(
            Paragraph(
                f"Table: {escape(str(table_name))}",
                styles["Heading2"],
            )
        )

        profile_table = _pdf_dataframe_table(
            profile, colors, Table, TableStyle
        )

        if profile_table:
            story.append(profile_table)

        story.append(Spacer(1, 5 * mm))

    # Numeric Analysis
    story.append(
        Paragraph("3. Numeric Analysis", styles["Heading1"])
    )

    for table_name, analysis in report_data[
        "numeric_analysis"
    ].items():

        if analysis.empty:
            continue

        story.append(
            Paragraph(
                f"Table: {escape(str(table_name))}",
                styles["Heading2"],
            )
        )

        numeric_table = _pdf_dataframe_table(
            analysis, colors, Table, TableStyle
        )

        if numeric_table:
            story.append(numeric_table)

        story.append(Spacer(1, 5 * mm))

    # Categorical Analysis
    story.append(
        Paragraph("4. Categorical Analysis", styles["Heading1"])
    )

    for table_name, analysis in report_data[
        "categorical_analysis"
    ].items():

        if analysis.empty:
            continue

        story.append(
            Paragraph(
                f"Table: {escape(str(table_name))}",
                styles["Heading2"],
            )
        )

        category_table = _pdf_dataframe_table(
            analysis, colors, Table, TableStyle
        )

        if category_table:
            story.append(category_table)

        story.append(Spacer(1, 5 * mm))

    # Confirmed Relationships
    story.append(
        Paragraph("5. Confirmed Relationships", styles["Heading1"])
    )

    relationship_table = _pdf_dataframe_table(
        report_data["relationships"], colors, Table, TableStyle
    )

    if relationship_table:
        story.append(relationship_table)
    else:
        story.append(
            Paragraph(
                "No confirmed relationships available.",
                styles["Normal"],
            )
        )

    # Report Notes
    story.append(
        Paragraph("6. Report Notes", styles["Heading1"])
    )

    story.append(
        Paragraph(
            "Numeric statistics are calculated from available numeric "
            "columns. Categorical analysis displays up to five most "
            "frequent non-missing values per categorical column. "
            "Excel preview sheets contain up to the first 100 rows "
            "per table. Missing percentages are calculated across "
            "all cells. Duplicate rows are exact full-row matches.",
            styles["Normal"],
        )
    )

    doc.build(story)

    output.seek(0)
    return output.getvalue()
