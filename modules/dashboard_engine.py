import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.io as pio


def create_dashboard_pdf(
    df, 
    kpis, 
    table_name, 
    charts=None,
    insights=None
):

    from io import BytesIO
    from datetime import datetime

    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.enums import TA_LEFT, TA_CENTER
    from reportlab.lib.units import mm
    from reportlab.platypus import (
        SimpleDocTemplate,
        Paragraph,
        Spacer,
        Table,
        TableStyle,
        Image,
        PageBreak,
        KeepTogether
    )

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=landscape(A4),
        rightMargin=14 * mm,
        leftMargin=14 * mm,
        topMargin=15 * mm,
        bottomMargin=14 * mm
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "DashboardTitle",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=23,
        leading=28,
        textColor=colors.HexColor("#17365D"),
        alignment=TA_LEFT,
        spaceAfter=5
    )

    subtitle_style = ParagraphStyle(
        "DashboardSubtitle",
        parent=styles["Normal"],
        fontSize=9,
        textColor=colors.HexColor("#64748B"),
        spaceAfter=12
    )

    section_style = ParagraphStyle(
        "DashboardSection",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=13,
        textColor=colors.HexColor("#17365D"),
        spaceBefore=10,
        spaceAfter=8
    )

    small_style = ParagraphStyle(
        "DashboardSmall",
        parent=styles["Normal"],
        fontSize=8,
        textColor=colors.HexColor("#64748B")
    )

    elements = []

    # -------------------------------------------------
    # HEADER
    # -------------------------------------------------

    elements.append(
        Paragraph("BUSINESS PERFORMANCE DASHBOARD", title_style)
    )

    elements.append(
        Paragraph(
            f"Dataset: {table_name} &nbsp;&nbsp; | &nbsp;&nbsp; "
            f"Generated: {datetime.now().strftime('%d %b %Y, %I:%M %p')}",
            subtitle_style
        )
    )

    # -------------------------------------------------
    # KPI CARDS
    # -------------------------------------------------

    elements.append(
        Paragraph("Business Performance Overview", section_style)
    )

    kpi_items = list(kpis.items())

    if kpi_items:

        kpi_rows = []

        for start in range(0, len(kpi_items), 4):

            row = []

            for name, value in kpi_items[start:start + 4]:

                if value is None or pd.isna(value):
                    formatted = "N/A"
                elif isinstance(value, (int, float)):
                    if name in [
                        "Total Orders",
                        "Total Customers",
                        "Units Sold"
                    ]:
                        formatted = f"{int(value):,}"
                    elif name == "Average Rating":
                        formatted = f"{value:,.2f} / 5"
                    else:
                        formatted = f"{value:,.2f}"
                else:
                    formatted = str(value)

                card = Table(
                    [
                        [Paragraph(
                            f"<font color='#64748B'>{name}</font>",
                            styles["Normal"]
                        )],
                        [Paragraph(
                            f"<font color='#17365D'><b>{formatted}</b></font>",
                            styles["Heading2"]
                        )]
                    ],
                    colWidths=[58 * mm],
                    rowHeights=[9 * mm, 14 * mm]
                )

                card.setStyle(
                    TableStyle([
                        ("BACKGROUND", (0, 0), (-1, -1),
                         colors.HexColor("#EFF6FF")),
                        ("BOX", (0, 0), (-1, -1), 0.8,
                         colors.HexColor("#BFDBFE")),
                        ("LEFTPADDING", (0, 0), (-1, -1), 9),
                        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                        ("TOPPADDING", (0, 0), (-1, -1), 5),
                        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                    ])
                )

                row.append(card)

            while len(row) < 4:
                row.append("")

            kpi_rows.append(row)

        kpi_table = Table(
            kpi_rows,
            colWidths=[64 * mm] * 4,
            hAlign="LEFT"
        )

        kpi_table.setStyle(
            TableStyle([
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 3),
                ("RIGHTPADDING", (0, 0), (-1, -1), 3),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ])
        )

        elements.append(kpi_table)

    else:
        elements.append(
            Paragraph("No business KPIs detected.", small_style)
        )

    elements.append(Spacer(1, 8))

    # -------------------------------------------------
    # DATASET SUMMARY
    # -------------------------------------------------

    elements.append(
        Paragraph("Dataset Summary", section_style)
    )

    summary_data = [
        ["Total Records", "Total Columns", "Missing Cells", "Duplicate Rows"],
        [
            f"{len(df):,}",
            f"{len(df.columns):,}",
            f"{int(df.isna().sum().sum()):,}",
            f"{int(df.duplicated().sum()):,}"
        ]
    ]

    summary_table = Table(
        summary_data,
        colWidths=[64 * mm] * 4
    )

    summary_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0),
             colors.HexColor("#17365D")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("BACKGROUND", (0, 1), (-1, 1),
             colors.HexColor("#F1F5F9")),
            ("TEXTCOLOR", (0, 1), (-1, 1),
             colors.HexColor("#17365D")),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTNAME", (0, 1), (-1, 1), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("GRID", (0, 0), (-1, -1), 0.5,
             colors.HexColor("#CBD5E1")),
            ("PADDING", (0, 0), (-1, -1), 9),
        ])
    )

    elements.append(summary_table)
    
    
    # -------------------------------------------------
    # EXECUTIVE SUMMARY
    # -------------------------------------------------

    from xml.sax.saxutils import escape

    elements.append(
        Paragraph("Executive Summary", section_style)
    )

    summary_text = (
        f"The selected dataset contains {len(df):,} records "
        f"and {len(df.columns):,} columns. "
    )

    if "Total Revenue" in kpis:
        summary_text += (
            f"Recorded revenue is "
            f"{kpis['Total Revenue']:,.2f}. "
        )

    if "Total Profit" in kpis:
        summary_text += (
            f"Recorded profit is "
            f"{kpis['Total Profit']:,.2f}. "
        )

    if "Total Customers" in kpis:
        summary_text += (
            f"The dataset contains "
            f"{int(kpis['Total Customers']):,} unique customers. "
        )

    if "Total Orders" in kpis:
        summary_text += (
            f"It contains {int(kpis['Total Orders']):,} unique orders. "
        )

    elements.append(
        Paragraph(
            escape(summary_text),
            styles["Normal"]
        )
    )

    elements.append(Spacer(1, 8))

    # -------------------------------------------------
    # BUSINESS INSIGHTS
    # -------------------------------------------------

    elements.append(
        Paragraph("Key Business Insights", section_style)
    )

    if insights:

        for index, insight in enumerate(insights, start=1):

            safe_insight = escape(str(insight))

            elements.append(
                Paragraph(
                    f"<b>{index}.</b> {safe_insight}",
                    styles["Normal"]
                )
            )

            elements.append(Spacer(1, 5))

    else:

        elements.append(
            Paragraph(
                "No automatic business insights available.",
                styles["Normal"]
            )
        )

    elements.append(Spacer(1, 10))


    # -------------------------------------------------
    # CHARTS
    # -------------------------------------------------

    if charts:

        elements.append(
            Paragraph("Business Analytics", section_style)
        )

        chart_images = []

        for fig in charts:

            try:
                image_bytes = fig.to_image(
                    format="png",
                    width=1100,
                    height=650,
                    scale=1
                )

                image_buffer = BytesIO(image_bytes)

                chart_image = Image(
                    image_buffer,
                    width=125 * mm,
                    height=72 * mm
                )

                chart_images.append(chart_image)

            except Exception:
                continue

        # Two charts per row
        for start in range(0, len(chart_images), 2):

            row = chart_images[start:start + 2]

            while len(row) < 2:
                row.append("")

            chart_table = Table(
                [row],
                colWidths=[130 * mm, 130 * mm]
            )

            chart_table.setStyle(
                TableStyle([
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                    ("LEFTPADDING", (0, 0), (-1, -1), 2),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 2),
                    ("TOPPADDING", (0, 0), (-1, -1), 5),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
                ])
            )

            elements.append(chart_table)

    # -------------------------------------------------
    # FILTERED DATA PREVIEW
    # -------------------------------------------------

    elements.append(PageBreak())

    elements.append(
        Paragraph("Filtered Dataset Preview", section_style)
    )

    elements.append(
        Paragraph(
            f"Showing up to 20 rows from {len(df):,} filtered records.",
            small_style
        )
    )

    preview = df.head(20).copy()

    # Limit columns to keep the PDF readable
    preview = preview.iloc[:, :10]

    preview = preview.fillna("").astype(str)

    table_data = [
        preview.columns.tolist()
    ] + preview.values.tolist()

    preview_table = Table(
        table_data,
        repeatRows=1
    )

    preview_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0),
             colors.HexColor("#17365D")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
                colors.white,
                colors.HexColor("#EFF6FF")
            ]),
            ("GRID", (0, 0), (-1, -1), 0.3,
             colors.HexColor("#CBD5E1")),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 7),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("LEFTPADDING", (0, 0), (-1, -1), 5),
            ("RIGHTPADDING", (0, 0), (-1, -1), 5),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ])
    )

    elements.append(preview_table)

    # -------------------------------------------------
    # FOOTER
    # -------------------------------------------------

    def add_footer(canvas, doc):

        canvas.saveState()

        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.HexColor("#64748B"))

        canvas.drawString(
            14 * mm,
            8 * mm,
            "Universal Business Dashboard | AI Excel Analyst"
        )

        canvas.drawRightString(
            landscape(A4)[0] - 14 * mm,
            8 * mm,
            f"Page {doc.page}"
        )

        canvas.restoreState()

    document.build(
        elements,
        onFirstPage=add_footer,
        onLaterPages=add_footer
    )

    buffer.seek(0)

    return buffer.getvalue()



def build_dashboard_dataframe(
    tables,
    relationships=None,
    base_table=None
):
    """
    Build a dashboard dataframe using confirmed many-to-one
    relationships only. The base table controls row granularity.
    """

    if not tables:
        return pd.DataFrame(), [], ["No tables available."]

    valid_tables = {
        name: df
        for name, df in tables.items()
        if isinstance(df, pd.DataFrame) and not df.empty
    }

    if not valid_tables:
        return pd.DataFrame(), [], ["No non-empty tables available."]

    if base_table not in valid_tables:
        base_table = max(
            valid_tables,
            key=lambda name: len(valid_tables[name])
        )

    result = valid_tables[base_table].copy()

    used_tables = [base_table]
    join_notes = []

    relationships = relationships or []

    for rel in relationships:

        source = rel.get("source_table")
        target = rel.get("target_table")
        source_col = rel.get("source_column")
        target_col = rel.get("target_column")

        # Only join dimensions directly related to the base table.
        if source != base_table:
            continue

        if target not in valid_tables:
            continue

        if target in used_tables:
            continue

        if source_col not in result.columns:
            join_notes.append(
                f"Skipped {target}: source column not found."
            )
            continue

        right = valid_tables[target].copy()

        if target_col not in right.columns:
            join_notes.append(
                f"Skipped {target}: target column not found."
            )
            continue

        left_key = (
            result[source_col]
            .astype("string")
            .str.strip()
            .replace("", pd.NA)
        )

        right_key = (
            right[target_col]
            .astype("string")
            .str.strip()
            .replace("", pd.NA)
        )

        # Parent key must be unique for a many-to-one join.
        if right_key.dropna().duplicated().any():
            join_notes.append(
                f"Skipped {target}: parent key is not unique."
            )
            continue

        temp_key = "__dashboard_join_key__"

        while temp_key in result.columns or temp_key in right.columns:
            temp_key += "_"

        left = result.copy()
        left[temp_key] = left_key

        right[temp_key] = right_key

        # Avoid duplicate column names after joining.
        rename_columns = {}

        for col in right.columns:
            if col != temp_key and col in left.columns:
                rename_columns[col] = f"{target}__{col}"

        right = right.rename(columns=rename_columns)

        original_rows = len(left)

        try:
            merged = left.merge(
                right,
                on=temp_key,
                how="left",
                validate="many_to_one",
                sort=False
            )

        except (pd.errors.MergeError, ValueError) as error:
            join_notes.append(
                f"Skipped {target}: safe join failed ({error})."
            )
            continue

        merged = merged.drop(columns=[temp_key])

        # Never accept unexpected row multiplication.
        if len(merged) != original_rows:
            join_notes.append(
                f"Skipped {target}: row count changed."
            )
            continue

        result = merged
        used_tables.append(target)

        join_notes.append(
            f"Joined {target}: "
            f"{source}.{source_col} → {target}.{target_col}"
        )

    if len(used_tables) == 1:
        join_notes.append(
            "No eligible confirmed dimension relationship was joined."
        )

    return result, used_tables, join_notes




def get_numeric_columns(df):
    """Return columns containing numeric data."""

    return [
        col
        for col in df.columns
        if pd.api.types.is_numeric_dtype(df[col])
        and not pd.api.types.is_bool_dtype(df[col])
    ]


def get_date_columns(df, minimum_valid_ratio=0.70):
    """Detect date columns, including dates stored as strings."""

    date_columns = []

    for col in df.columns:

        if pd.api.types.is_datetime64_any_dtype(df[col]):
            date_columns.append(col)
            continue

        if not (
            pd.api.types.is_object_dtype(df[col])
            or pd.api.types.is_string_dtype(df[col])
        ):
            continue

        non_null = df[col].dropna()

        if non_null.empty:
            continue

        try:
            parsed = pd.to_datetime(
                non_null,
                errors="coerce",
                format="mixed"
            )

            valid_ratio = parsed.notna().mean()

            if valid_ratio >= minimum_valid_ratio:
                date_columns.append(col)

        except (ValueError, TypeError):
            continue

    return date_columns


def get_categorical_columns(df, maximum_unique=100):
    """Return useful categorical columns for dashboard filters."""

    columns = []

    for col in df.columns:

        if col in get_numeric_columns(df):
            continue

        if col in get_date_columns(df):
            continue

        unique_count = df[col].nunique(dropna=True)

        if 1 < unique_count <= maximum_unique:
            columns.append(col)

    return columns


# =========================================================
# 2. DATE CONVERSION
# =========================================================

def convert_date_column(df, date_column):
    """Convert a selected date column safely."""

    result = df.copy()

    if date_column is None:
        return result

    result[date_column] = pd.to_datetime(
        result[date_column],
        errors="coerce",
        format="mixed"
    )

    return result


# =========================================================
# 3. FILTER DATA
# =========================================================

def apply_dashboard_filters(
    df,
    date_column=None,
    start_date=None,
    end_date=None,
    category_filters=None
):
    """Apply date and categorical filters without modifying source data."""

    result = df.copy()

    category_filters = category_filters or {}

    # Date filter
    if date_column and date_column in result.columns:

        result = convert_date_column(result, date_column)

        if start_date is not None:
            result = result[
                result[date_column].dt.date >= start_date
            ]

        if end_date is not None:
            result = result[
                result[date_column].dt.date <= end_date
            ]

    # Category filters
    for column, selected_values in category_filters.items():

        if column not in result.columns:
            continue

        if selected_values is None:
            continue

        if len(selected_values) == 0:
            continue

        result = result[
            result[column].astype(str).isin(
                [str(value) for value in selected_values]
            )
        ]

    return result.copy()


# =========================================================
# 4. KPI CALCULATIONS
# =========================================================

def calculate_dashboard_kpis(df, metric_column=None):

    kpis = {
        "total_rows": int(len(df)),
        "total_columns": int(len(df.columns)),
        "missing_cells": int(df.isna().sum().sum()),
        "duplicate_rows": int(df.duplicated().sum()),
        "metric_sum": None,
        "metric_average": None,
        "metric_minimum": None,
        "metric_maximum": None,
    }

    if metric_column and metric_column in df.columns:

        values = pd.to_numeric(
            df[metric_column],
            errors="coerce"
        ).dropna()

        if not values.empty:

            kpis["metric_sum"] = float(values.sum())
            kpis["metric_average"] = float(values.mean())
            kpis["metric_minimum"] = float(values.min())
            kpis["metric_maximum"] = float(values.max())

    return kpis


def detect_business_kpis(df):
    """
    Automatically detect business KPIs from available columns.
    """

    import re

    column_lookup = {
        re.sub(r"[^a-z0-9]", "", str(col).lower()): col
        for col in df.columns
    }

    def find_column(aliases):
        for alias in aliases:
            key = re.sub(r"[^a-z0-9]", "", alias.lower())

            if key in column_lookup:
                return column_lookup[key]

        return None

    kpis = {}

    # 1. Revenue
    revenue_col = find_column([
        "revenue",
        "total_revenue",
        "sales",
        "total_sales",
        "line_revenue",
        "purchase_amount",
        "purchase_amount_usd",
        "amount",
        "order_amount",
        "total_amount",
        "net_sales"
    ])

    if revenue_col:
        revenue_values = pd.to_numeric(
            df[revenue_col],
            errors="coerce"
        ).dropna()

        if not revenue_values.empty:
            kpis["Total Revenue"] = revenue_values.sum()

    # 2. Profit
    profit_col = find_column([
        "profit",
        "total_profit",
        "net_profit",
        "line_profit",
        "profit_amount"
    ])

    if profit_col:
        profit_values = pd.to_numeric(
            df[profit_col],
            errors="coerce"
        ).dropna()

        if not profit_values.empty:
            kpis["Total Profit"] = profit_values.sum()

    # 3. Orders
    order_col = find_column([
        "order_id",
        "orderid",
        "order_number",
        "order_no",
        "transaction_id",
        "invoice_id",
        "purchase_id"
    ])

    total_orders = None

    if order_col:
        total_orders = df[order_col].nunique()

        if total_orders > 0:
            kpis["Total Orders"] = total_orders

    # 4. Customers
    customer_col = find_column([
        "customer_id",
        "customerid",
        "customer_number",
        "client_id",
        "user_id"
    ])

    if customer_col:
        total_customers = df[customer_col].nunique()

        if total_customers > 0:
            kpis["Total Customers"] = total_customers

    # 5. Average Order Value
    if (
        revenue_col
        and total_orders
        and total_orders > 0
        and "Total Revenue" in kpis
    ):
        kpis["Average Order Value"] = (
            kpis["Total Revenue"] / total_orders
        )

    # 6. Quantity / Units Sold
    quantity_col = find_column([
        "quantity",
        "qty",
        "units_sold",
        "total_quantity",
        "product_quantity"
    ])

    if quantity_col:
        quantity_values = pd.to_numeric(
            df[quantity_col],
            errors="coerce"
        ).dropna()

        if not quantity_values.empty:
            kpis["Units Sold"] = quantity_values.sum()

    # 7. Average Rating
    rating_col = find_column([
        "review_rating",
        "rating",
        "customer_rating",
        "product_rating",
        "average_rating"
    ])

    if rating_col:
        rating_values = pd.to_numeric(
            df[rating_col],
            errors="coerce"
        ).dropna()

        if not rating_values.empty:
            kpis["Average Rating"] = rating_values.mean()

    return kpis


def detect_business_columns(df):

    import re

    column_lookup = {
        re.sub(r"[^a-z0-9]", "", str(col).lower()): col
        for col in df.columns
    }

    def find_column(aliases):

        for alias in aliases:

            key = re.sub(
                r"[^a-z0-9]",
                "",
                alias.lower()
            )

            if key in column_lookup:
                return column_lookup[key]

        return None

    return {
        "revenue": find_column([
            "revenue", "sales", "total_sales",
            "total_revenue", "line_revenue",
            "amount", "purchase_amount",
            "purchase_amount_usd"
        ]),

        "profit": find_column([
            "profit", "total_profit",
            "net_profit", "line_profit"
        ]),

        "date": find_column([
            "order_date", "date",
            "purchase_date", "transaction_date",
            "created_at", "invoice_date"
        ]),

        "category": find_column([
            "category", "product_category",
            "category_name"
        ]),

        "status": find_column([
            "order_status", "status",
            "delivery_status"
        ]),

        "product": find_column([
            "product_name", "product",
            "item_name", "item_purchased"
        ]),

        "city": find_column([
            "city", "customer_city",
            "shipping_city", "location"
        ]),

        "channel": find_column([
            "sales_channel", "channel",
            "order_channel"
        ]),

        "gender": find_column([
            "gender", "customer_gender"
        ]),

        "season": find_column(["season"]),

        "rating": find_column([
            "review_rating", "rating",
            "customer_rating"
        ])
    }
    


def generate_business_insights(df, business_kpis, business_columns):
    """Generate automatic business insights from available columns."""

    insights = []

    if df.empty:
        return ["No data available for business insights."]

    # 1. Dataset overview
    insights.append(
        f"The dashboard is analysing {len(df):,} records "
        f"across {len(df.columns):,} columns."
    )

    # 2. Revenue analysis
    revenue_col = business_columns.get("revenue")

    if revenue_col and revenue_col in df.columns:

        revenue_data = df[[revenue_col]].copy()

        revenue_data[revenue_col] = pd.to_numeric(
            revenue_data[revenue_col],
            errors="coerce"
        )

        total_revenue = revenue_data[revenue_col].sum()

        insights.append(
            f"Total revenue recorded is {total_revenue:,.2f}."
        )

    # 3. Top category
    category_col = business_columns.get("category")

    if category_col and category_col in df.columns:

        if revenue_col and revenue_col in df.columns:

            working = df[[category_col, revenue_col]].copy()

            working[revenue_col] = pd.to_numeric(
                working[revenue_col],
                errors="coerce"
            )

            grouped = (
                working.dropna()
                .groupby(category_col)[revenue_col]
                .sum()
                .sort_values(ascending=False)
            )

            if not grouped.empty:

                top_name = grouped.index[0]
                top_value = grouped.iloc[0]

                insights.append(
                    f"{top_name} is the highest-revenue category, "
                    f"contributing {top_value:,.2f}."
                )

        else:

            top_category = df[category_col].dropna().mode()

            if not top_category.empty:
                insights.append(
                    f"{top_category.iloc[0]} is the most frequently "
                    f"occurring category."
                )

    # 4. Top product
    product_col = business_columns.get("product")

    if product_col and product_col in df.columns:

        top_product = df[product_col].dropna().mode()

        if not top_product.empty:
            insights.append(
                f"{top_product.iloc[0]} is the most frequently "
                f"appearing product in the dataset."
            )

    # 5. Top city / location
    city_col = business_columns.get("city")

    if city_col and city_col in df.columns:

        top_city = df[city_col].dropna().mode()

        if not top_city.empty:
            insights.append(
                f"{top_city.iloc[0]} is the most frequently "
                f"appearing location."
            )

    # 6. Profit
    if "Total Profit" in business_kpis:

        insights.append(
            f"Total recorded profit is "
            f"{business_kpis['Total Profit']:,.2f}."
        )

    # 7. Rating
    if "Average Rating" in business_kpis:

        insights.append(
            f"The average customer rating is "
            f"{business_kpis['Average Rating']:.2f} out of 5."
        )

    # 8. Data quality
    missing_count = int(df.isna().sum().sum())
    duplicate_count = int(df.duplicated().sum())

    insights.append(
        f"The dataset contains {missing_count:,} missing cells "
        f"and {duplicate_count:,} duplicate rows."
    )

    return insights





def render_auto_business_charts(df, business_columns):
    """
    Generate colorful interactive charts automatically.
    """

    if df.empty:
        st.info("No data available for charts.")
        return []

    revenue_col = business_columns.get("revenue")
    profit_col = business_columns.get("profit")

    chart_columns = [
            ("Category", business_columns.get("category")),
            ("Product", business_columns.get("product")),
            ("City / Location", business_columns.get("city")),
            ("Sales Channel", business_columns.get("channel")),
            ("Order Status", business_columns.get("status")),
            ("Gender", business_columns.get("gender")),
            ("Season", business_columns.get("season")),
            ("Rating", business_columns.get("rating"))

    ]

    st.subheader("Business Analytics Overview")

    chart_items = []

    color_palette = [
        "#2563EB",
        "#16A34A",
        "#F59E0B",
        "#9333EA",
        "#EC4899",
        "#0891B2",
        "#EA580C"
    ]

    for index, (label, group_col) in enumerate(chart_columns):

        if not group_col or group_col not in df.columns:
            continue

        # Revenue chart
        if revenue_col and revenue_col in df.columns:

            chart_data = df[[group_col, revenue_col]].copy()

            chart_data[revenue_col] = pd.to_numeric(
                chart_data[revenue_col],
                errors="coerce"
            )

            chart_data = chart_data.dropna()

            if not chart_data.empty:

                grouped = (
                    chart_data.groupby(group_col)[revenue_col]
                    .sum()
                    .nlargest(10)
                    .reset_index()
                )

                if not grouped.empty:

                    fig = px.bar(
                        grouped,
                        x=revenue_col,
                        y=group_col,
                        orientation="h",
                        title=f"Revenue by {label}",
                        color=revenue_col,
                        color_continuous_scale=[
                            "#BFDBFE",
                            color_palette[index % len(color_palette)]
                        ],
                        template="plotly_white",
                        text_auto=".2s"
                    )

                    fig.update_layout(
                        height=350,
                        showlegend=False,
                        margin=dict(l=10, r=20, t=55, b=20),
                        yaxis={"categoryorder": "total ascending"}
                    )

                    chart_items.append(fig)

        # Distribution chart when revenue is unavailable
        else:

            grouped = (
                df[group_col]
                .dropna()
                .value_counts()
                .head(10)
                .reset_index()
            )

            if not grouped.empty:

                grouped.columns = [group_col, "Count"]

                fig = px.bar(
                    grouped,
                    x="Count",
                    y=group_col,
                    orientation="h",
                    title=f"Distribution by {label}",
                    color="Count",
                    color_continuous_scale=[
                        "#FED7AA",
                        color_palette[index % len(color_palette)]
                    ],
                    template="plotly_white",
                    text_auto=True
                )

                fig.update_layout(
                    height=350,
                    showlegend=False,
                    margin=dict(l=10, r=20, t=55, b=20),
                    yaxis={"categoryorder": "total ascending"}
                )

                chart_items.append(fig)

        # Profit chart
        if profit_col and profit_col in df.columns:

            profit_data = df[[group_col, profit_col]].copy()

            profit_data[profit_col] = pd.to_numeric(
                profit_data[profit_col],
                errors="coerce"
            )

            profit_data = profit_data.dropna()

            if not profit_data.empty:

                grouped_profit = (
                    profit_data.groupby(group_col)[profit_col]
                    .sum()
                    .nlargest(10)
                    .reset_index()
                )

                if not grouped_profit.empty:

                    fig = px.bar(
                        grouped_profit,
                        x=profit_col,
                        y=group_col,
                        orientation="h",
                        title=f"Profit by {label}",
                        color=profit_col,
                        color_continuous_scale="Greens",
                        template="plotly_white",
                        text_auto=".2s"
                    )

                    fig.update_layout(
                        height=350,
                        showlegend=False,
                        margin=dict(l=10, r=20, t=55, b=20),
                        yaxis={"categoryorder": "total ascending"}
                    )

                    chart_items.append(fig)

    # Display charts in two-column layout
    if chart_items:

        for start in range(0, len(chart_items), 2):

            columns = st.columns(2)

            for column, fig in zip(
                columns,
                chart_items[start:start + 2]
            ):
                column.plotly_chart(
                    fig,
                    use_container_width=True
                )

    else:
        st.info(
            "No suitable columns found to generate charts."
        )
    return chart_items            

    
    


# =========================================================
# 5. TREND ANALYSIS
# =========================================================

def build_trend_data(
    df,
    date_column,
    metric_column=None,
    aggregation="sum",
    frequency="Month"
):
    """Create date-wise data for a line chart."""

    if date_column not in df.columns:
        return pd.DataFrame()

    working = convert_date_column(df, date_column)

    working = working.dropna(subset=[date_column]).copy()

    if working.empty:
        return pd.DataFrame()

    if frequency == "Day":
        working["_period"] = (
            working[date_column].dt.strftime("%Y-%m-%d")
        )

    elif frequency == "Year":
        working["_period"] = (
            working[date_column].dt.strftime("%Y")
        )

    else:
        working["_period"] = (
            working[date_column].dt.to_period("M").astype(str)
        )

    if metric_column and metric_column in working.columns:

        working["_metric"] = pd.to_numeric(
            working[metric_column],
            errors="coerce"
        )

        if aggregation == "mean":
            result = working.groupby("_period")["_metric"].mean()

        elif aggregation == "count":
            result = working.groupby("_period")["_metric"].count()

        elif aggregation == "max":
            result = working.groupby("_period")["_metric"].max()

        elif aggregation == "min":
            result = working.groupby("_period")["_metric"].min()

        else:
            result = working.groupby("_period")["_metric"].sum()

        return result.reset_index(name="value")

    result = working.groupby("_period").size()

    return result.reset_index(name="value")


# =========================================================
# 6. CATEGORY ANALYSIS
# =========================================================

def build_category_data(
    df,
    category_column,
    metric_column=None,
    aggregation="sum",
    top_n=10
):
    """Create category-wise analysis."""

    if category_column not in df.columns:
        return pd.DataFrame()

    working = df.copy()

    if metric_column and metric_column in working.columns:

        working["_metric"] = pd.to_numeric(
            working[metric_column],
            errors="coerce"
        )

        if aggregation == "mean":
            result = working.groupby(
                category_column,
                dropna=False
            )["_metric"].mean()

        elif aggregation == "count":
            result = working.groupby(
                category_column,
                dropna=False
            )["_metric"].count()

        elif aggregation == "max":
            result = working.groupby(
                category_column,
                dropna=False
            )["_metric"].max()

        elif aggregation == "min":
            result = working.groupby(
                category_column,
                dropna=False
            )["_metric"].min()

        else:
            result = working.groupby(
                category_column,
                dropna=False
            )["_metric"].sum()

        result = result.sort_values(ascending=False).head(top_n)

        return result.reset_index(name="value")

    result = (
        working[category_column]
        .value_counts(dropna=False)
        .head(top_n)
    )

    return result.rename_axis(
        category_column
    ).reset_index(name="record_count")


# =========================================================
# 7. NUMBER FORMATTING
# =========================================================

def format_number(value):

    if value is None:
        return "N/A"

    return f"{value:,.2f}"


# =========================================================
# 8. STREAMLIT DASHBOARD
# =========================================================

def render_advanced_dashboard(tables, relationships=None):

    st.title("📊 Advanced Business Dashboard")

    st.caption(
        "Interactive dashboard generated from your uploaded datasets."
    )

    if not tables:

        st.warning("Please upload a dataset first.")
        return


    table_names = [
        name for name, table in tables.items()
        if isinstance(table, pd.DataFrame) and not table.empty
    ]

    if not table_names:
        st.warning("No valid datasets available.")
        return

    base_table = st.selectbox(
        "Select Primary / Transaction Table",
        table_names,
        key="dashboard_base_table"
    )

    # Build a unified dataframe using confirmed relationships
    df, used_tables, join_notes = build_dashboard_dataframe(
        tables=tables,
        relationships=relationships,
        base_table=base_table
    )

    if df.empty:
        st.warning("Unable to build dashboard dataset.")
        return

    st.success(
        f"Dashboard data prepared using {len(used_tables)} table(s)."
    )

    with st.expander("View Dashboard Data Sources"):
        st.write("Tables used:", used_tables)

        for note in join_notes:
            st.write("•", note)


    st.divider()

    numeric_columns = get_numeric_columns(df)
    date_columns = get_date_columns(df)
    categorical_columns = get_categorical_columns(df)

    # -----------------------------------------------------
    # DASHBOARD CONFIGURATION
    # -----------------------------------------------------

    st.subheader("Dashboard Configuration")

    config_col1, config_col2, config_col3 = st.columns(3)

    with config_col1:

        metric_column = st.selectbox(
            "Select Metric",
            ["None"] + numeric_columns,
            key="dashboard_metric"
        )

    with config_col2:

        date_column = st.selectbox(
            "Select Date Column",
            ["None"] + date_columns,
            key="dashboard_date"
        )

    with config_col3:

        aggregation = st.selectbox(
            "Aggregation",
            ["sum", "mean", "count", "max", "min"],
            key="dashboard_aggregation"
        )

    metric_column = (
        None if metric_column == "None"
        else metric_column
    )

    date_column = (
        None if date_column == "None"
        else date_column
    )

    # -----------------------------------------------------
    # FILTERS
    # -----------------------------------------------------

    st.subheader("Dashboard Filters")

    category_filters = {}

    if date_column:

        date_df = convert_date_column(df, date_column)

        valid_dates = date_df[date_column].dropna()

        if not valid_dates.empty:

            min_date = valid_dates.min().date()
            max_date = valid_dates.max().date()

            selected_dates = st.date_input(
                "Select Date Range",
                value=(min_date, max_date),
                min_value=min_date,
                max_value=max_date,
                key="dashboard_date_range"
            )

            if isinstance(selected_dates, (tuple, list)):

                if len(selected_dates) == 2:
                    start_date, end_date = selected_dates

                elif len(selected_dates) == 1:
                    start_date = selected_dates[0]
                    end_date = selected_dates[0]

                else:
                    start_date = None
                    end_date = None

            else:
                start_date = selected_dates
                end_date = selected_dates

        else:
            start_date = None
            end_date = None

    else:
        start_date = None
        end_date = None

    if categorical_columns:

        selected_filter_columns = st.multiselect(
            "Choose Category Filters",
            categorical_columns,
            key="dashboard_filter_columns"
        )

        if selected_filter_columns:

            filter_columns = st.columns(
                min(len(selected_filter_columns), 3)
            )

            for index, column in enumerate(selected_filter_columns):

                with filter_columns[index % len(filter_columns)]:

                    values = sorted(
                        df[column].dropna().astype(str).unique().tolist()
                    )

                    selected_values = st.multiselect(
                        f"Filter: {column}",
                        values,
                        default=values,
                        key=f"dashboard_filter_{column}"
                    )

                    category_filters[column] = selected_values

    # -----------------------------------------------------
    # APPLY FILTERS
    # -----------------------------------------------------

    filtered_df = apply_dashboard_filters(
        df,
        date_column=date_column,
        start_date=start_date,
        end_date=end_date,
        category_filters=category_filters
    )

    st.divider()

    if filtered_df.empty:

        st.warning("No records found for the selected filters.")
        return

    # -----------------------------------------------------
    # KPI CARDS
    # -----------------------------------------------------

    
    st.subheader("Business Performance Overview")

    business_kpis = detect_business_kpis(filtered_df)

    if business_kpis:

        kpi_items = list(business_kpis.items())

        kpi_colors = [
            "#2563EB",
            "#16A34A",
            "#EA580C",
            "#9333EA",
            "#0891B2",
            "#DB2777",
            "#CA8A04",
            "#475569"
        ]

        for start in range(0, len(kpi_items), 4):

            current_row = kpi_items[start:start + 4]
            columns = st.columns(len(current_row))

            for index, (col, item) in enumerate(
                zip(columns, current_row)
            ):

                label, value = item

                if label in [
                    "Total Orders",
                    "Total Customers",
                    "Units Sold"
                ]:
                    display_value = f"{int(value):,}"

                elif label == "Average Rating":
                    display_value = f"{value:,.2f} / 5"

                else:
                    display_value = f"{value:,.2f}"

                color = kpi_colors[
                    (start + index) % len(kpi_colors)
                ]

                card_html = f"""
                <div style="
                    background: linear-gradient(
                        135deg, {color}, {color}CC
                    );
                    padding: 20px;
                    border-radius: 12px;
                    min-height: 115px;
                    box-shadow: 0 4px 10px rgba(0,0,0,0.12);
                ">
                    <p style="
                        color: white;
                        font-size: 14px;
                        margin: 0;
                    ">{label}</p>

                    <h2 style="
                        color: white;
                        font-size: 25px;
                        margin-top: 12px;
                    ">{display_value}</h2>
                </div>
                """

                with col:
                    st.html(card_html)

    else:
        st.info("No standard business KPIs detected.")

    

    
    
    st.divider()
    
    # AUTOMATIC BUSINESS COLUMN DETECTION

    business_columns = detect_business_columns(filtered_df)

    # Automatic Business Insights
    business_insights = generate_business_insights(
        filtered_df,
        business_kpis,
        business_columns
    )

    st.subheader("💡 Automatic Business Insights")

    for insight in business_insights:
        st.info(insight)

    dashboard_charts = render_auto_business_charts(
        filtered_df,
        business_columns
    )
    

    st.subheader("Detected Business Columns")

    detected_columns = {
        name.replace("_", " ").title(): column
        for name, column in business_columns.items()
        if column is not None
    }

    if detected_columns:
        for name, column in detected_columns.items():
            st.write(f"**{name}:** `{column}`")
    else:
        st.info("No standard business columns detected.")
    

    

    # -----------------------------------------------------
    # TREND CHART
    # -----------------------------------------------------

    st.subheader("Time Trend Analysis")

    if date_column:

        frequency = st.selectbox(
            "Trend Frequency",
            ["Day", "Month", "Year"],
            index=1,
            key="dashboard_trend_frequency"
        )
        
        
        trend_data = build_trend_data(
            filtered_df,
            date_column,
            metric_column,
            aggregation,
            frequency
        )
            
        
        if not trend_data.empty:

            trend_fig = px.line(
                trend_data,
                x="_period",
                y="value",
                markers=True,
                title=f"{aggregation.title()} Trend by {frequency}",
                template="plotly_white"
            )

            trend_fig.update_layout(
                height=400,
                xaxis_title="Period",
                yaxis_title=metric_column or "Record Count"
            )

            st.plotly_chart(
                trend_fig,
                use_container_width=True
            )

            dashboard_charts.append(trend_fig)

            with st.expander("View Trend Data"):
                st.dataframe(
                    trend_data,
                    use_container_width=True
                )
    

            
        else:
            st.info("No valid date data available for trend analysis.")

    else:

        st.info(
            "Select a date column to enable Time Trend Analysis."
        )

    st.divider()

    # -----------------------------------------------------
    # CATEGORY CHART
    # -----------------------------------------------------

    st.subheader("Category Performance Analysis")

    available_categories = get_categorical_columns(filtered_df)

    if available_categories:

        business_columns = detect_business_columns(filtered_df)

        preferred_category = business_columns.get("category")

        default_index = (
            available_categories.index(preferred_category)
            if preferred_category in available_categories
            else 0
        )

        selected_category = st.selectbox(
            "Select Category",
            available_categories,
            index=default_index,
            key="dashboard_category"
        )

        top_n = st.slider(
            "Show Top Categories",
            min_value=5,
            max_value=20,
            value=10,
            key="dashboard_top_n"
        )

        category_data = build_category_data(
            filtered_df,
            selected_category,
            metric_column,
            aggregation,
            top_n
        )

        if not category_data.empty:

            value_column = (
                "value" if "value" in category_data.columns
                else "record_count"
            )
            
            category_fig = px.bar(
                category_data,
                x=selected_category,
                y=value_column,
                title=f"{aggregation.title()} by {selected_category}",
                color=value_column,
                color_continuous_scale="Blues",
                template="plotly_white",
                text_auto=".2s"
            )

            category_fig.update_layout(
                height=400,
                xaxis_title=selected_category,
                yaxis_title=value_column
            )

            st.plotly_chart(
                category_fig,
                use_container_width=True
            )

            dashboard_charts.append(category_fig)
    

                            

            with st.expander("View Category Data"):
                st.dataframe(
                    category_data,
                    use_container_width=True
                )

    else:

        st.info("No suitable categorical columns found.")

    st.divider()

    # -----------------------------------------------------
    # DATA PREVIEW AND DOWNLOAD
    # -----------------------------------------------------

    st.subheader("Filtered Dataset Preview")

    st.caption(
        f"Showing {len(filtered_df):,} filtered rows "
        f"out of {len(df):,} original rows."
    )

    st.dataframe(
        filtered_df.head(1000),
        use_container_width=True
    )

    csv_data = filtered_df.to_csv(index=False).encode("utf-8-sig")

    st.download_button(
        label="📥 Download Filtered Dataset (CSV)",
        data=csv_data,
        file_name=f"{base_table}_filtered.csv",
        mime="text/csv",
        key="dashboard_download_csv"
    )
    
    pdf_data = create_dashboard_pdf(
        filtered_df,
        business_kpis,
        base_table,
        charts=dashboard_charts,
        insights=business_insights
    )

    st.download_button(
        label="📄 Download Business Dashboard PDF",
        data=pdf_data,
        file_name="business_dashboard_report.pdf",
        mime="application/pdf",
        key="dashboard_download_pdf"
    )
    
    
    import html

    html_parts = []

    html_parts.append("""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">

        <title>Universal Business Dashboard</title>

        <style>
            body {
                margin: 0;
                padding: 30px;
                background: #F1F5F9;
                font-family: Arial, sans-serif;
                color: #1E293B;
            }

            .header {
                background: linear-gradient(135deg, #17365D, #2563EB);
                color: white;
                padding: 28px;
                border-radius: 14px;
                margin-bottom: 25px;
            }

            .header h1 {
                margin: 0 0 10px;
                font-size: 28px;
            }

            .section {
                background: white;
                padding: 22px;
                margin-bottom: 22px;
                border-radius: 12px;
                box-shadow: 0 2px 8px rgba(0,0,0,0.06);
            }

            .kpi-grid {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
                gap: 15px;
            }

            .kpi-card {
                background: #EFF6FF;
                border-left: 5px solid #2563EB;
                padding: 18px;
                border-radius: 9px;
            }

            .kpi-label {
                color: #64748B;
                font-size: 14px;
            }

            .kpi-value {
                color: #17365D;
                font-size: 24px;
                font-weight: bold;
                margin-top: 10px;
            }

            .insight {
                background: #F8FAFC;
                border-left: 4px solid #16A34A;
                padding: 13px;
                margin: 10px 0;
                border-radius: 5px;
            }

            .chart-container {
                margin: 15px 0;
                overflow-x: auto;
            }

            .footer {
                text-align: center;
                color: #64748B;
                font-size: 12px;
                padding: 20px;
            }

            @media (max-width: 600px) {
                body {
                    padding: 12px;
                }
            }
        </style>
    </head>

    <body>
    """)

    # Header
    html_parts.append(f"""
        <div class="header">
            <h1>Universal Business Dashboard</h1>
            <p>AI Excel Analyst | Interactive Business Intelligence Report</p>
            <p>Dataset: {html.escape(str(base_table))}</p>
            <p>Records: {len(filtered_df):,} |
               Columns: {len(filtered_df.columns):,}</p>
        </div>
    """)

    # Executive Summary
    summary_text = (
        f"This dashboard analyses {len(filtered_df):,} records "
        f"across {len(filtered_df.columns):,} columns."
    )

    if "Total Revenue" in business_kpis:
        summary_text += (
            f" Total Revenue: "
            f"{business_kpis['Total Revenue']:,.2f}."
        )

    if "Total Profit" in business_kpis:
        summary_text += (
            f" Total Profit: "
            f"{business_kpis['Total Profit']:,.2f}."
        )

    html_parts.append(f"""
        <div class="section">
            <h2>Executive Summary</h2>
            <p>{html.escape(summary_text)}</p>
        </div>
    """)

    # KPI Cards
    html_parts.append("""
        <div class="section">
            <h2>Business Performance Overview</h2>
            <div class="kpi-grid">
    """)

    for name, value in business_kpis.items():

        if value is None or pd.isna(value):
            display_value = "N/A"

        elif name in [
            "Total Orders",
            "Total Customers",
            "Units Sold"
        ]:
            display_value = f"{int(value):,}"

        elif name == "Average Rating":
            display_value = f"{value:,.2f} / 5"

        else:
            display_value = f"{value:,.2f}"

        html_parts.append(f"""
            <div class="kpi-card">
                <div class="kpi-label">
                    {html.escape(str(name))}
                </div>
                <div class="kpi-value">
                    {html.escape(display_value)}
                </div>
            </div>
        """)

    html_parts.append("""
            </div>
        </div>
    """)

    # Business Insights
    html_parts.append("""
        <div class="section">
            <h2>Key Business Insights</h2>
    """)

    for insight in business_insights:

        html_parts.append(f"""
            <div class="insight">
                {html.escape(str(insight))}
            </div>
        """)

    html_parts.append("</div>")

    # Interactive Charts
    html_parts.append("""
        <div class="section">
            <h2>Business Analytics & Charts</h2>
    """)

    
    for index, fig in enumerate(dashboard_charts):

        html_parts.append('<div class="chart-container">')

        html_parts.append(
            pio.to_html(
                fig,
                full_html=False,
                include_plotlyjs=True if index == 0 else False
            )
        )

        html_parts.append("</div>")
    
    
    
    # Filtered data preview
    html_parts.append("""
        <div class="section">
            <h2>Filtered Dataset Preview</h2>
            <p>Showing up to 20 rows of filtered data.</p>
    """)

    preview_html = filtered_df.head(20).to_html(
        index=False,
        border=0,
        classes="data-table",
        escape=True
    )

    html_parts.append(preview_html)

    html_parts.append("""
        <style>
            .data-table {
                width: 100%;
                border-collapse: collapse;
                font-size: 12px;
            }

            .data-table th {
                background: #17365D;
                color: white;
                padding: 10px;
                text-align: left;
            }

            .data-table td {
                padding: 8px;
                border-bottom: 1px solid #E2E8F0;
            }

            .data-table tr:nth-child(even) {
                background: #EFF6FF;
            }
        </style>
    """)

    html_parts.append("</div>")

    
    

    # Footer
    html_parts.append("""
        <div class="footer">
            Generated by AI Excel Analyst
        </div>
    """)

    html_parts.append("</body></html>")

    html_report = "\n".join(html_parts)

    
    

    st.download_button(
        label="📊 Download Interactive HTML Dashboard",
        data=html_report,
        file_name="business_dashboard.html",
        mime="text/html",
        key="dashboard_download_html"
    )