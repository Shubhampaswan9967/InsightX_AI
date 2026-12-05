
import streamlit as st
import pandas as pd
import plotly.express as px


def show_multi_table_dashboard(tables):

    st.title("📈 Multi-Table Business Dashboard")

    if not tables:
        st.warning("Please upload multiple tables first.")
        return

    table_name = st.selectbox(
        "Select table",
        list(tables.keys()),
        key="dashboard_table"
    )

    df = tables[table_name]

    if df.empty:
        st.warning("Selected table is empty.")
        return

    st.subheader(f"Overview: {table_name}")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Rows", f"{len(df):,}")
    col2.metric("Total Columns", len(df.columns))
    col3.metric("Missing Values", int(df.isna().sum().sum()))
    col4.metric("Duplicate Rows", int(df.duplicated().sum()))

    st.divider()

    numeric_columns = df.select_dtypes(
        include="number"
    ).columns.tolist()

    categorical_columns = df.select_dtypes(
        include=["object", "string", "category"]
    ).columns.tolist()

    if not numeric_columns:
        st.info("No numeric columns available for charts.")
        st.dataframe(df.head(100), use_container_width=True)
        return

    metric_column = st.selectbox(
        "Select numeric metric",
        numeric_columns,
        key="dashboard_metric"
    )

    if categorical_columns:

        group_column = st.selectbox(
            "Group by",
            categorical_columns,
            key="dashboard_group"
        )

        chart_data = (
            df.groupby(group_column, dropna=False)[metric_column]
            .sum()
            .reset_index()
            .sort_values(metric_column, ascending=False)
            .head(15)
        )

        st.subheader("Metric by Category")

        fig = px.bar(
            chart_data,
            x=group_column,
            y=metric_column,
            title=f"{metric_column} by {group_column}"
        )

        st.plotly_chart(fig, use_container_width=True)

        fig2 = px.pie(
            chart_data,
            names=group_column,
            values=metric_column,
            title=f"Distribution of {metric_column}"
        )

        st.plotly_chart(fig2, use_container_width=True)

    st.subheader("Numeric Distribution")

    fig3 = px.histogram(
        df,
        x=metric_column,
        title=f"Distribution of {metric_column}"
    )

    st.plotly_chart(fig3, use_container_width=True)

    st.subheader("Data Preview")

    st.dataframe(
        df.head(100),
        use_container_width=True
    )
