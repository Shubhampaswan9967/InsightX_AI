
import streamlit as st
import pandas as pd


from modules.logger_config import logger

from modules.database_manager import (
    create_dataset_tables,
    save_user_dataset,
    list_user_datasets,
    load_user_dataset,
    delete_user_dataset,
)




from modules.security_utils import (
    validate_file_extension,
    validate_upload_size,
)

from modules.report_engine import (
    build_report_data,
    generate_excel_report,
    generate_pdf_report,
)

from modules.ai_provider import (
    get_provider_status,
    generate_ai_response,
    explain_verified_result,
    AIProviderError
)
from modules.forecasting_engine import run_forecasting
from modules.clustering_engine import run_kmeans_clustering
from modules.classification_engine import train_classification_models

from modules.regression_engine import train_regression_models

from modules.dashboard_engine import render_advanced_dashboard

from modules.ollama_client import (
    ask_multi_table_ai,
    get_ollama_status
)

from modules.safe_relationship_engine import (
    profile_keys,
    detect_relationship_candidates,
    validate_join,
    perform_safe_join
)
from modules.advanced_profiler import build_advanced_profile
from modules.data_validation import validate_table
from modules.data_quality_audit import audit_table
from modules.multi_table_reports import (
    create_multi_table_excel_report,
    create_multi_table_pdf_report
)
from modules.multi_table_dashboard import show_multi_table_dashboard
from modules.multi_table_analyzer import analyze_tables
from modules.multi_table_cleaner import clean_table
from modules.er_diagram import create_er_diagram
from modules.relationship_detector import detect_relationships
from modules.multi_table_loader import load_multiple_files
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.lib import colors
from io import BytesIO

from modules.ai_insights import generate_ai_insights

from modules.data_qa import answer_dataset_question



from modules.report_generator import (
    create_excel_report,
    create_pdf_dataset_report
)

from modules.database import create_tables
from modules.auth import (
    register_user, 
    login_user,
    send_password_reset_otp,
    reset_password
)    
    

from modules.data_analyzer import (
    get_analysis_summary,
    get_numeric_analysis,
    get_categorical_analysis,
    get_top_values,
    get_correlation_analysis,
    generate_business_insights
)

import plotly.express as px

from modules.data_loader import (
    load_dataset,
    get_excel_sheet_names
)

from modules.data_profiler import get_profile


from modules.data_cleaner import (
    clean_dataset,
    convert_column_type,
    detect_outliers
)


from modules.history import (
    save_analysis,
    get_user_history,
    get_history_report
)


def create_pdf_report(report_text):
    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()
    story = []

    for line in report_text.split("\n"):
        line = line.strip()

        if not line:
            story.append(Spacer(1, 8))
            continue

        if line.startswith("# "):
            story.append(Paragraph(line[2:], styles["Title"]))
        elif line.startswith("## "):
            story.append(Paragraph(line[3:], styles["Heading2"]))
        else:
            clean_line = (
                line.replace("&", "&amp;")
                .replace("<", "&lt;")
                .replace(">", "&gt;")
                .replace("**", "")
            )
            story.append(Paragraph(clean_line, styles["BodyText"]))

        story.append(Spacer(1, 6))

    doc.build(story)
    buffer.seek(0)

    return buffer.getvalue()

# ----------------------------------
# PAGE CONFIG
# ----------------------------------

st.set_page_config(
    page_title="AI Excel Analyst",
    page_icon="📊",
    layout="wide"
)

logger.info("AI Excel Analyst application started")


# ----------------------------------
# SESSION STATE
# ----------------------------------

if "dataset" not in st.session_state:
    st.session_state.dataset = None

if "dataset_name" not in st.session_state:
    st.session_state.dataset_name = None

if "selected_file_name" not in st.session_state:
    st.session_state.selected_file_name = None


if "cleaned_dataset" not in st.session_state:
    st.session_state.cleaned_dataset = None

if "cleaning_summary" not in st.session_state:
    st.session_state.cleaning_summary = None
    
    
    

# ----------------------------------
# MULTI-TABLE SESSION STATE
# ----------------------------------

if "tables" not in st.session_state:
    st.session_state.tables = {}
    
if "raw_tables" not in st.session_state:
    st.session_state.raw_tables = {}    

if "active_table_name" not in st.session_state:
    st.session_state.active_table_name = None

if "relationships" not in st.session_state:
    st.session_state.relationships = []
    

if "confirmed_relationships" not in st.session_state:
    st.session_state.confirmed_relationships = []    

if "table_sources" not in st.session_state:
    st.session_state.table_sources = {}
    



# ----------------------------------
# CUSTOM CSS
# ----------------------------------

st.markdown("""
<style>

.stApp {
    background-color: #F5F7FB;
}

[data-testid="stSidebar"] {
    background-color: #111827;
}

[data-testid="stSidebar"] * {
    color: white;
}

.metric-card {
    background: white;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #E5E7EB;
}

</style>
""", unsafe_allow_html=True)



def show_auth_screen():

    st.title("AI Excel Analyst")
    st.subheader("Welcome! Please login or register.")

    login_tab, register_tab, forgot_tab = st.tabs(
        ["Login", "Register", "Forgot Password"]
    )

    # LOGIN TAB
    with login_tab:

        email = st.text_input(
            "Email",
            key="login_email"
        )

        password = st.text_input(
            "Password",
            type="password",
            key="login_password"
        )

        if st.button("Login", key="login_button"):

            if not email or not password:
                st.warning("Enter email and password.")

            else:
                user = login_user(email.strip(), password)

                if user:
                    st.session_state.user = user
                    st.rerun()

                else:
                    st.error("Invalid email or password.")

    # REGISTER TAB
    with register_tab:

        username = st.text_input(
            "Username",
            key="register_username"
        )

        new_email = st.text_input(
            "Email",
            key="register_email"
        )

        new_password = st.text_input(
            "Password",
            type="password",
            key="register_password"
        )

        if st.button("Create Account", key="register_button"):

            if not username.strip() or not new_email.strip() or not new_password:
                st.warning("Please fill all fields.")

            elif len(new_password) < 8:
                st.warning("Password must have at least 8 characters.")

            else:
                success, message = register_user(
                    username.strip(),
                    new_email.strip(),
                    new_password
                )

                if success:
                    st.success(message)

                else:
                    st.error(message)

    # FORGOT PASSWORD TAB
    with forgot_tab:

        st.subheader("Reset Your Password")

        reset_email = st.text_input(
            "Registered Email",
            key="reset_email"
        )

        if st.button("Send OTP", key="send_otp_button"):

            if not reset_email.strip() or "@" not in reset_email:
                st.warning("Please enter a valid email address.")

            else:
                send_password_reset_otp(reset_email)

                st.info(
                    "If this email is registered and email delivery "
                    "is configured, an OTP will be sent. Check your inbox "
                    "and spam folder."
                )

        st.divider()

        st.write("Enter the OTP received in your email.")

        otp = st.text_input(
            "6-Digit OTP",
            max_chars=6,
            key="reset_otp"
        )

        new_reset_password = st.text_input(
            "New Password",
            type="password",
            key="new_reset_password"
        )

        confirm_password = st.text_input(
            "Confirm New Password",
            type="password",
            key="confirm_reset_password"
        )

        if st.button("Reset Password", key="reset_password_button"):

            if not reset_email.strip() or not otp or not new_reset_password or not confirm_password:
                st.warning("Please fill all fields.")

            elif not otp.isdigit() or len(otp) != 6:
                st.warning("Enter a valid 6-digit OTP.")

            elif len(new_reset_password) < 8:
                st.warning("Password must have at least 8 characters.")

            elif new_reset_password != confirm_password:
                st.error("Passwords do not match.")

            else:
                success, message = reset_password(
                    reset_email.strip(),
                    otp,
                    new_reset_password
                )

                if success:
                    st.success(message)

                else:
                    st.error(message)


try:
    create_tables()
    create_dataset_tables()

except Exception as e:
    logger.exception("Database initialization failed")

    st.error(
        "Database connection failed. "
        "Please check your database service and configuration."
    )

    with st.expander("Technical Error Details"):
        st.exception(e)

    st.stop()
# try:
#     create_tables()
#     create_dataset_tables()
# except Exception as e:
#     st.error(f"Database connection failed: {e}")
#     st.stop()

if "user" not in st.session_state:
    st.session_state.user = None

if st.session_state.user is None:
    show_auth_screen()
    st.stop()                    

user_id = st.session_state.user.get("id")

if user_id is None:
    st.error("Logged-in user ID is missing.")
    st.stop()

user_id = int(user_id)

# ----------------------------------
# NAVIGATION
# ----------------------------------

menu_options = [
    "🏠 Home Dashboard",
    "📁 Upload Dataset",
    "📋 Data Preview",
    "🧹 Data Cleaning",
    "📊 Data Analysis",
    "💡 AI Insights",
    "🤖 Ask AI",
    #"📈 Multi-Table Dashboard",
    "📉 Regression Analysis",
    "🧠 Classification Analysis",
    "🔵 Clustering Analysis",
    "📅 Forecasting Analysis",
    #"📊 Advanced Dashboard",
    "📊 Business Dashboard",
    #"📄 Generate Report",
    "📄 Professional Reports",
    #"📑 Multi-Table Reports",
    "🕘 Analysis History",
    "⚙️ AI Provider Settings",
    "💾 My Saved Datasets"
]


def navigate(page):
    st.session_state.menu = page


with st.sidebar:

    st.title("📊 AI Excel Analyst")

    st.caption("SMART DATA INSIGHT")

    st.divider()

    menu = st.radio(
        "MAIN MENU",
        menu_options,
        key="menu"
    )

    st.divider()

    st.caption("VERSION 1.0")


    st.sidebar.write(
    f"Welcome, {st.session_state.user['username']}"
   )
    
    st.sidebar.write("User Details Debug:")
    st.sidebar.write(st.session_state.user)
    
    st.write("Logged-in User Details:")
    st.write("User ID:", st.session_state.user.get("id"))
    st.write("User ID (alternative):", st.session_state.user.get("user_id"))

if st.sidebar.button("Logout"):
    st.session_state.user = None
    st.session_state.chat_history = []
    st.rerun()





# ----------------------------------
# HOME DASHBOARD
# ----------------------------------

if menu == "🏠 Home Dashboard":

    st.title("Welcome to AI Excel Analyst 👋")

    st.write(
        "Your intelligent data analysis workspace."
    )

    df = st.session_state.dataset

    if df is not None:

        profile = get_profile(df)

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Rows", profile["total_rows"])

        col2.metric("Total Columns", profile["total_columns"])

        col3.metric("Missing Values", profile["total_missing"])

        col4.metric("Duplicate Rows", profile["duplicate_rows"])

        st.success(
            f"Active Dataset: {st.session_state.dataset_name}"
        )

    else:

        st.info("Upload a dataset to get started.")

        st.button(
            "Upload Dataset",
            on_click=navigate,
            args=("📁 Upload Dataset",)
        )


# ----------------------------------
# UPLOAD DATASET
# ----------------------------------


elif menu == "📁 Upload Dataset":

    st.title("📁 Upload Dataset")

    st.write(
        "Upload multiple CSV files or Excel workbooks."
    )

    uploaded_files = st.file_uploader(
        "Choose CSV or Excel files",
        type=["csv", "xlsx", "xlsm"],
        accept_multiple_files=True,
        max_upload_size=50
    )

    if uploaded_files:

        st.write("### Selected Files")

        for file in uploaded_files:
            st.write(f"📄 {file.name}")

        if st.button("Load All Tables", type="primary"):

            try:

                with st.spinner("Loading all tables..."):

                    loaded_tables = load_multiple_files(
                        uploaded_files
                    )

                if not loaded_tables:
                    st.error("No tables found.")

                elif any(df.empty for df in loaded_tables.values()):
                    st.error(
                        "One or more tables are empty. "
                        "Please check your files."
                    )

                else:

                    #st.session_state.tables = loaded_tables
                    
                    # Keep an untouched copy of original uploaded data
                    st.session_state.raw_tables = {
                        name: df.copy(deep=True)
                        for name, df in loaded_tables.items()
                    }

                    # Working copies used by the application
                    st.session_state.tables = {
                        name: df.copy(deep=True)
                        for name, df in loaded_tables.items()
                    }
 

                    first_table_name = next(
                        iter(loaded_tables)
                    )

                    # Maintain compatibility with old features
                    st.session_state.active_table_name = (
                        first_table_name
                    )

                    st.session_state.dataset = (
                        loaded_tables[first_table_name].copy()
                    )

                    st.session_state.dataset_name = (
                        first_table_name
                    )

                    st.session_state.cleaned_dataset = None
                    st.session_state.cleaning_summary = None
                    st.session_state.outlier_report = None
                    st.session_state.ai_insights_result = None

                    
                    st.session_state.relationships = []
                    st.session_state.confirmed_relationships = []

                    st.session_state.table_sources = {}
                    st.session_state.cleaning_results = {}

                    st.session_state.chat_history = []
                    st.session_state.ai_insights_result = None

                    st.session_state.cleaned_dataset = None
                    st.session_state.cleaning_summary = None
                    st.session_state.outlier_report = None


                    st.success(
                        f"{len(loaded_tables)} tables loaded successfully!"
                    )

                    st.rerun()

            except Exception as e:

                st.error("Unable to load files.")

                with st.expander("Technical Error Details"):
                    st.exception(e)

    if st.session_state.tables:

        st.write("### Loaded Tables")

        for table_name, df in st.session_state.tables.items():

            st.write(
                f"📊 **{table_name}** — "
                f"{df.shape[0]} rows × {df.shape[1]} columns"
            )
            
        
        st.divider()

        st.write("### Select Table")

        table_names = list(st.session_state.tables.keys())

        selected_table = st.selectbox(
            "Choose a table",
            table_names,
            index=(
                table_names.index(st.session_state.active_table_name)
                if st.session_state.active_table_name in table_names
                else 0
            )
        )

        st.session_state.active_table_name = selected_table

        selected_df = st.session_state.tables[selected_table]

        # Update old single-dataset features
        st.session_state.dataset = selected_df.copy()
        st.session_state.dataset_name = selected_table

        st.write("### Table Information")

        col1, col2 = st.columns(2)

        col1.metric("Total Rows", selected_df.shape[0])
        col2.metric("Total Columns", selected_df.shape[1])

        st.write("### Data Preview")

        st.dataframe(
            selected_df.head(100),
            use_container_width=True
        )

        st.write("### Column Information")

        column_info = pd.DataFrame({
            "Column Name": selected_df.columns,
            "Data Type": selected_df.dtypes.astype(str).values,
            "Missing Values": selected_df.isnull().sum().values
        })

        st.dataframe(
            column_info,
            use_container_width=True
        )
        
        st.divider()

        st.write("## Advanced Table Relationships")

        # 1. Key profiling
        st.write("### 1. Candidate Key Profile")

        key_profile_df = profile_keys(
            st.session_state.tables
        )

        st.dataframe(
            key_profile_df,
            use_container_width=True,
            hide_index=True
        )

        # 2. Relationship detection
        st.write("### 2. Detect Relationship Candidates")

        minimum_match = st.slider(
            "Minimum matching percentage",
            min_value=10,
            max_value=100,
            value=50,
            step=5,
            key="relationship_match_threshold"
        )

        if st.button(
            "Detect Relationships",
            type="primary",
            key="advanced_detect_relationships"
        ):
            with st.spinner("Checking table relationships..."):
                st.session_state.relationships = (
                    detect_relationship_candidates(
                        st.session_state.tables,
                        minimum_match_percentage=float(minimum_match)
                    )
                )

                # Reset old confirmations after a new detection run.
                st.session_state.confirmed_relationships = []

        if st.session_state.relationships:

            st.success(
                f"{len(st.session_state.relationships)} "
                "relationship candidates found."
            )

            relationship_df = pd.DataFrame(
                st.session_state.relationships
            )

            relationship_df["confirmed"] = False

            edited_relationships = st.data_editor(
                relationship_df,
                use_container_width=True,
                hide_index=True,
                key="advanced_relationship_editor",
                column_config={
                    "confirmed": st.column_config.CheckboxColumn(
                        "Confirm"
                    )
                },
                disabled=[
                    column for column in relationship_df.columns
                    if column != "confirmed"
                ]
            )

            if st.button(
                "Save Confirmed Relationships",
                key="save_advanced_relationships"
            ):
                confirmed_df = edited_relationships[
                    edited_relationships["confirmed"] == True
                ].drop(columns=["confirmed"])

                st.session_state.confirmed_relationships = (
                    confirmed_df.to_dict("records")
                )

                st.success(
                    f"{len(st.session_state.confirmed_relationships)} "
                    "relationships saved."
                )

        else:
            st.info(
                "Click Detect Relationships to discover possible "
                "connections between your tables."
            )

        # 3. Show confirmed relationships and ER diagram
        st.write("### 3. Confirmed Relationships")

        if st.session_state.confirmed_relationships:

            st.dataframe(
                pd.DataFrame(
                    st.session_state.confirmed_relationships
                ),
                use_container_width=True,
                hide_index=True
            )

            diagram = create_er_diagram(
                st.session_state.tables,
                st.session_state.confirmed_relationships
            )

            st.write("### Entity Relationship Diagram")

            st.graphviz_chart(
                diagram,
                use_container_width=True
            )

        else:
            st.info(
                "No confirmed relationships yet. "
                "Review and confirm the suggestions above."
            )

        # 4. Safe join builder
        st.divider()
        st.write("## 4. Safe Join Builder")

        available_tables = list(
            st.session_state.tables.keys()
        )

        if len(available_tables) >= 2:

            join_col1, join_col2 = st.columns(2)

            with join_col1:
                left_table = st.selectbox(
                    "Select Left Table",
                    available_tables,
                    key="safe_join_left_table"
                )

            right_table_options = [
                name for name in available_tables
                if name != left_table
            ]

            with join_col2:
                right_table = st.selectbox(
                    "Select Right Table",
                    right_table_options,
                    key="safe_join_right_table"
                )

            left_df = st.session_state.tables[left_table]
            right_df = st.session_state.tables[right_table]

            join_col1, join_col2 = st.columns(2)

            with join_col1:
                left_key = st.selectbox(
                    "Left Table Join Column",
                    list(left_df.columns),
                    key="safe_join_left_key"
                )

            with join_col2:
                right_key = st.selectbox(
                    "Right Table Join Column",
                    list(right_df.columns),
                    key="safe_join_right_key"
                )

            join_type = st.selectbox(
                "Join Type",
                ["left", "inner", "right", "outer"],
                format_func=lambda value: value.title(),
                key="safe_join_type"
            )

            output_limit = st.number_input(
                "Maximum allowed output rows",
                min_value=1000,
                max_value=5000000,
                value=1000000,
                step=1000,
                key="safe_join_output_limit"
            )

            if st.button(
                "Validate Join",
                key="validate_safe_join"
            ):

                try:
                    st.session_state.safe_join_preview = None
                    join_report = validate_join(
                        left_df,
                        right_df,
                        left_key,
                        right_key,
                        join_type=join_type,
                        max_output_rows=int(output_limit)
                    )

                    st.session_state.safe_join_report = join_report

                except Exception as error:
                    st.session_state.safe_join_report = None
                    st.error(str(error))

            join_report = st.session_state.get(
                "safe_join_report"
            )

            if join_report:

                st.write("### Join Validation Report")

                metric1, metric2, metric3 = st.columns(3)

                metric1.metric(
                    "Relationship",
                    join_report["cardinality"]
                )

                metric2.metric(
                    "Estimated Output Rows",
                    f'{join_report["estimated_output_rows"]:,}'
                )

                metric3.metric(
                    "Matching Distinct Keys",
                    f'{join_report["overlapping_distinct_keys"]:,}'
                )

                report_df = pd.DataFrame([
                    {
                        "Check": "Left unmatched rows",
                        "Result": join_report["left_unmatched_rows"]
                    },
                    {
                        "Check": "Right unmatched rows",
                        "Result": join_report["right_unmatched_rows"]
                    },
                    {
                        "Check": "Left duplicate key rows",
                        "Result": join_report["left_duplicate_key_rows"]
                    },
                    {
                        "Check": "Right duplicate key rows",
                        "Result": join_report["right_duplicate_key_rows"]
                    },
                    {
                        "Check": "Maximum allowed output rows",
                        "Result": join_report["max_output_rows"]
                    }
                ])

                st.dataframe(
                    report_df,
                    use_container_width=True,
                    hide_index=True
                )

                if join_report["safe_to_proceed"]:

                    st.success(
                        "Validation passed. You can preview and "
                        "create this join."
                    )

                    if st.button(
                        "Preview Join",
                        key="preview_safe_join"
                    ):
                        try:
                            preview_df, preview_report = (
                                perform_safe_join(
                                    left_df,
                                    right_df,
                                    left_key,
                                    right_key,
                                    join_type=join_type,
                                    max_output_rows=int(output_limit)
                                )
                            )

                            st.session_state.safe_join_preview = (
                                preview_df
                            )

                        except Exception as error:
                            st.error(str(error))

                else:
                    st.error(
                        "Join blocked because estimated output rows "
                        "exceed the configured limit."
                    )

            preview_df = st.session_state.get(
                "safe_join_preview"
            )

            if preview_df is not None:

                st.write("### Join Preview")

                st.caption(
                    f"Preview: {len(preview_df):,} rows × "
                    f"{len(preview_df.columns)} columns"
                )

                st.dataframe(
                    preview_df.head(100),
                    use_container_width=True
                )

                output_table_name = st.text_input(
                    "New joined table name",
                    value=f"{left_table}_{right_table}_joined",
                    key="safe_join_output_name"
                )

                if st.button(
                    "Save Joined Table",
                    type="primary",
                    key="save_safe_join"
                ):

                    clean_output_name = output_table_name.strip()

                    if not clean_output_name:
                        st.error("Enter a valid table name.")

                    elif clean_output_name in st.session_state.tables:
                        st.error(
                            "A table with this name already exists. "
                            "Choose another name."
                        )

                    else:
                        st.session_state.tables[
                            clean_output_name
                        ] = preview_df.copy(deep=True)

                        st.session_state.raw_tables[
                            clean_output_name
                        ] = preview_df.copy(deep=True)

                        st.session_state.active_table_name = (
                            clean_output_name
                        )

                        st.session_state.safe_join_preview = None
                        st.session_state.safe_join_report = None

                        st.success(
                            f"Joined table '{clean_output_name}' saved."
                        )
                        st.rerun()

        else:
            st.info(
                "Upload at least two tables to use the Join Builder."
            )


        
        
        st.divider()

        st.write("## Multi-Table Data Cleaning & Quality Management")

        if not st.session_state.tables:

            st.info("Please upload tables first.")

        else:

            table_names = list(st.session_state.tables.keys())

            cleaning_table = st.selectbox(
                "Select table",
                table_names,
                key="phase1_cleaning_table"
            )

            raw_df = st.session_state.raw_tables.get(
                cleaning_table,
                st.session_state.tables[cleaning_table]
            )

            current_df = st.session_state.tables[cleaning_table]

            # =====================================
            # 1. DATA QUALITY AUDIT
            # =====================================

            st.write("### Data Quality Overview")

            audit = audit_table(current_df)

            cols = st.columns(5)

            cols[0].metric("Rows", audit["rows"])
            cols[1].metric("Columns", audit["columns"])
            cols[2].metric("Missing Cells", audit["missing_cells"])
            cols[3].metric("Duplicate Rows", audit["duplicate_rows"])
            cols[4].metric("Missing %", f"{audit['missing_percent']}%")

            with st.expander("Column Quality Report", expanded=True):

                st.dataframe(
                    audit["column_report"],
                    use_container_width=True,
                    hide_index=True
                )

            with st.expander("Numeric Statistical Summary"):

                if not audit["numeric_summary"].empty:

                    st.dataframe(
                        audit["numeric_summary"],
                        use_container_width=True,
                        hide_index=True
                    )

                else:

                    st.info("No numeric columns found.")

            # =====================================
            # 2. DATA VALIDATION
            # =====================================

            st.write("### Data Validation")

            validation_report = validate_table(current_df)

            if validation_report.empty:

                st.success("No validation issues detected.")

            else:

                severity_counts = (
                    validation_report["Severity"]
                    .value_counts()
                )

                v1, v2, v3 = st.columns(3)

                v1.metric(
                    "Critical",
                    int(severity_counts.get("Critical", 0))
                )

                v2.metric(
                    "High",
                    int(severity_counts.get("High", 0))
                )

                v3.metric(
                    "Medium",
                    int(severity_counts.get("Medium", 0))
                )

                st.dataframe(
                    validation_report,
                    use_container_width=True,
                    hide_index=True
                )

            st.download_button(
                "Download Validation Report",
                data=validation_report.to_csv(index=False).encode("utf-8-sig"),
                file_name=f"{cleaning_table}_validation_report.csv",
                mime="text/csv",
                use_container_width=True
            )

            # =====================================
            # 3. ORIGINAL VS CURRENT DATA
            # =====================================

            st.write("### Original vs Current Dataset")

            original_tab, current_tab = st.tabs([
                "Original Data",
                "Current Data"
            ])

            with original_tab:

                st.dataframe(
                    raw_df.head(100),
                    use_container_width=True
                )

            with current_tab:

                st.dataframe(
                    current_df.head(100),
                    use_container_width=True
                )

            # =====================================
            # 4. CLEANING CONTROLS
            # =====================================

            st.write("### Data Cleaning Configuration")

            remove_duplicates = st.checkbox(
                "Remove exact duplicate rows",
                value=True
            )

            trim_whitespace = st.checkbox(
                "Remove leading and trailing whitespace",
                value=True
            )

            blank_to_na = st.checkbox(
                "Convert blank text values to missing values",
                value=True
            )

            missing_strategy = st.selectbox(
                "Missing value handling",
                options=[
                    "keep",
                    "median_mode",
                    "mean_mode",
                    "zero_unknown"
                ],
                format_func=lambda value: {
                    "keep": "Keep missing values unchanged",
                    "median_mode": "Numeric Median + Categorical Mode",
                    "mean_mode": "Numeric Mean + Categorical Mode",
                    "zero_unknown": "Numeric Zero + Categorical Unknown"
                }[value]
            )

            st.caption(
                "Cleaning starts from the original uploaded data every time. "
                "This prevents repeated cleaning from changing previous results."
            )

            if st.button(
                "Run Data Cleaning",
                type="primary",
                use_container_width=True
            ):

                try:

                    cleaned_df, summary = clean_table(

                        raw_df.copy(deep=True),

                        remove_duplicates=remove_duplicates,

                        trim_whitespace=trim_whitespace,

                        blank_to_na=blank_to_na,

                        missing_strategy=missing_strategy
                    )

                    st.session_state.tables[cleaning_table] = (
                        cleaned_df.copy(deep=True)
                    )

                    st.session_state.cleaning_results[cleaning_table] = (
                        summary
                    )

                    st.session_state.active_table_name = cleaning_table

                    st.session_state.dataset = cleaned_df.copy(deep=True)

                    st.session_state.dataset_name = cleaning_table

                    st.session_state.cleaned_dataset = (
                        cleaned_df.copy(deep=True)
                    )

                    st.session_state.cleaning_summary = summary

                    st.session_state.outlier_report = None

                    st.success("Data cleaning completed successfully.")

                    st.rerun()

                except Exception as exc:

                    st.error("Cleaning failed.")

                    with st.expander("Technical error"):

                        st.exception(exc)

            # =====================================
            # 5. CLEANING SUMMARY
            # =====================================

            if cleaning_table in st.session_state.cleaning_results:

                st.write("### Cleaning Results")

                summary = st.session_state.cleaning_results[
                    cleaning_table
                ]

                c1, c2, c3, c4 = st.columns(4)

                c1.metric(
                    "Rows Before",
                    summary["Rows Before"]
                )

                c2.metric(
                    "Rows After",
                    summary["Rows After"]
                )

                c3.metric(
                    "Duplicates Removed",
                    summary["Duplicates Removed"]
                )

                c4.metric(
                    "Missing Values Filled",
                    summary["Missing Values"]
                )

                st.write(
                    "Missing values before:",
                    summary["Missing Before"]
                )

                st.write(
                    "Missing values after:",
                    summary["Missing After"]
                )

                st.write(
                    "Whitespace changes:",
                    summary["Whitespace Changes"]
                )

                st.write(
                    "Missing value strategy:",
                    summary["Missing Strategy"]
                )

            # =====================================
            # 6. RESTORE ORIGINAL DATA
            # =====================================

            if st.button(
                "Restore Original Dataset",
                use_container_width=True
            ):

                restored = raw_df.copy(deep=True)

                st.session_state.tables[cleaning_table] = restored

                st.session_state.cleaning_results.pop(
                    cleaning_table,
                    None
                )

                if st.session_state.active_table_name == cleaning_table:

                    st.session_state.dataset = restored.copy()

                    st.session_state.dataset_name = cleaning_table

                    st.session_state.cleaned_dataset = None

                    st.session_state.cleaning_summary = None

                    st.session_state.outlier_report = None

                st.success("Original dataset restored.")

                st.rerun()

            # =====================================
            # 7. EXPORT ORIGINAL / CLEANED DATA
            # =====================================

            st.write("### Export Dataset")

            export_col1, export_col2 = st.columns(2)

            with export_col1:

                csv_bytes = current_df.to_csv(
                    index=False
                ).encode("utf-8-sig")

                st.download_button(
                    "Download Current CSV",
                    data=csv_bytes,
                    file_name=f"{cleaning_table}_current.csv",
                    mime="text/csv",
                    use_container_width=True
                )

            with export_col2:

                original_bytes = raw_df.to_csv(
                    index=False
                ).encode("utf-8-sig")

                st.download_button(
                    "Download Original CSV",
                    data=original_bytes,
                    file_name=f"{cleaning_table}_original.csv",
                    mime="text/csv",
                    use_container_width=True
                )

            # Excel export
            excel_buffer = BytesIO()

            with pd.ExcelWriter(
                excel_buffer,
                engine="openpyxl"
            ) as writer:

                current_df.to_excel(
                    writer,
                    sheet_name="Current_Data",
                    index=False
                )

                raw_df.to_excel(
                    writer,
                    sheet_name="Original_Data",
                    index=False
                )

                audit["column_report"].to_excel(
                    writer,
                    sheet_name="Quality_Audit",
                    index=False
                )

                validation_report.to_excel(
                    writer,
                    sheet_name="Validation_Report",
                    index=False
                )

            st.download_button(
                "Download Complete Excel Data Package",
                data=excel_buffer.getvalue(),
                file_name=f"{cleaning_table}_data_package.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True
            )

            st.caption(
                "Original data is backed up in Streamlit session memory. "
                "For permanent backup, download the original data package."
            )

        
        # ==========================================
        # PHASE 2: ADVANCED DATA PROFILING
        # ==========================================

        st.divider()

        st.write("# Advanced Data Profiling")

        if not st.session_state.tables:

            st.info("Upload datasets to generate advanced profiles.")

        else:

            profile_table_name = st.selectbox(
                "Select dataset for advanced profiling",
                list(st.session_state.tables.keys()),
                key="advanced_profile_table"
            )

            profile_df = st.session_state.tables[
                profile_table_name
            ]

            profile = build_advanced_profile(
                profile_df,
                table_name=profile_table_name
            )

            # --------------------------------------
            # DATASET OVERVIEW
            # --------------------------------------

            st.write("## Dataset Overview")

            p1, p2, p3, p4, p5 = st.columns(5)

            p1.metric(
                "Total Rows",
                f"{profile['rows']:,}"
            )

            p2.metric(
                "Total Columns",
                f"{profile['columns']:,}"
            )

            p3.metric(
                "Memory Usage",
                f"{profile['memory_mb']} MB"
            )

            p4.metric(
                "Missing Values",
                f"{profile['missing_count']:,}"
            )

            p5.metric(
                "Duplicate Rows",
                f"{profile['duplicate_count']:,}"
            )

            # --------------------------------------
            # QUALITY SCORE
            # --------------------------------------

            st.write("## Data Quality Score")

            score = profile["quality_score"]["score"]

            score_grade = profile["quality_score"]["grade"]

            score_col1, score_col2 = st.columns([1, 2])

            with score_col1:

                st.metric(
                    "Quality Score",
                    f"{score}/100",
                    score_grade
                )

                st.progress(
                    int(score),
                    text=f"{score_grade} Data Quality"
                )

            with score_col2:

                st.write("### Score Calculation")

                penalty_df = pd.DataFrame(
                    [
                        {
                            "Factor": key.replace("_", " ").title(),
                            "Penalty": value
                        }
                        for key, value
                        in profile["quality_score"]["penalties"].items()
                    ]
                )

                st.dataframe(
                    penalty_df,
                    use_container_width=True,
                    hide_index=True
                )

            st.caption(
                "This is a deterministic heuristic score, not a universal "
                "measure of business correctness. Review the individual "
                "quality checks before making decisions."
            )

            # --------------------------------------
            # COLUMN PROFILE
            # --------------------------------------

            st.write("## Complete Column Profile")

            column_profile = profile["column_profile"]

            st.dataframe(
                column_profile,
                use_container_width=True,
                hide_index=True
            )

            st.download_button(
                "Download Column Profile CSV",
                data=column_profile.to_csv(
                    index=False
                ).encode("utf-8-sig"),
                file_name=f"{profile_table_name}_column_profile.csv",
                mime="text/csv",
                use_container_width=True
            )

            # --------------------------------------
            # NUMERIC PROFILE
            # --------------------------------------

            st.write("## Numerical Analysis")

            st.write(
                f"Numeric columns: {len(profile['numeric_columns'])}"
            )

            if not profile["numeric_summary"].empty:

                st.dataframe(
                    profile["numeric_summary"],
                    use_container_width=True,
                    hide_index=True
                )

            else:

                st.info("No numeric columns found.")

            # --------------------------------------
            # CATEGORICAL PROFILE
            # --------------------------------------

            st.write("## Categorical Analysis")

            st.write(
                f"Categorical columns: {len(profile['categorical_columns'])}"
            )

            if not profile["categorical_summary"].empty:

                st.dataframe(
                    profile["categorical_summary"],
                    use_container_width=True,
                    hide_index=True
                )

            else:

                st.info("No categorical columns found.")

            # --------------------------------------
            # DATE PROFILE
            # --------------------------------------

            st.write("## Date & Time Analysis")

            st.write(
                f"Potential date columns: {len(profile['datetime_columns'])}"
            )

            if not profile["date_summary"].empty:

                st.dataframe(
                    profile["date_summary"],
                    use_container_width=True,
                    hide_index=True
                )

            else:

                st.info("No date columns detected.")

            # --------------------------------------
            # RECOMMENDATIONS
            # --------------------------------------

            st.write("## Profiling Recommendations")

            for recommendation in profile["recommendations"]:

                st.warning(recommendation)

            # --------------------------------------
            # PROFILE EXPORT
            # --------------------------------------

            profile_buffer = BytesIO()

            with pd.ExcelWriter(
                profile_buffer,
                engine="openpyxl"
            ) as writer:

                column_profile.to_excel(
                    writer,
                    sheet_name="Column_Profile",
                    index=False
                )

                profile["numeric_summary"].to_excel(
                    writer,
                    sheet_name="Numeric_Profile",
                    index=False
                )

                profile["categorical_summary"].to_excel(
                    writer,
                    sheet_name="Categorical_Profile",
                    index=False
                )

                profile["date_summary"].to_excel(
                    writer,
                    sheet_name="Date_Profile",
                    index=False
                )

                penalty_df.to_excel(
                    writer,
                    sheet_name="Quality_Score",
                    index=False
                )

            st.download_button(
                "Download Complete Data Profile Excel",
                data=profile_buffer.getvalue(),
                file_name=f"{profile_table_name}_advanced_profile.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True
            )

        
        
        
        
        st.divider() 

        st.write("# Multi-Table Data Analysis")

        if st.session_state.tables:

            # Analyze all loaded tables
            overview_df, analysis_details = analyze_tables(
                st.session_state.tables
            )

            st.write("## Overall Table Analysis")

            st.dataframe(
                overview_df,
                use_container_width=True,
                hide_index=True
            )

            # Select table for detailed analysis
            st.write("## Detailed Table Analysis")

            analysis_table = st.selectbox(
                "Select table for detailed analysis",
                list(st.session_state.tables.keys()),
                key="analysis_table_selector"
            )

            selected_details = analysis_details[analysis_table]

            st.write("### Column Profile")

            st.dataframe(
                selected_details["column_profile"],
                use_container_width=True,
                hide_index=True
            )

            st.write("### Numeric Statistical Summary")

            numeric_summary = selected_details["numeric_summary"]

            if not numeric_summary.empty:

                st.dataframe(
                    numeric_summary,
                    use_container_width=True,
                    hide_index=True
                )

            else:

                st.info(
                    "This table does not contain numeric columns."
                )
        
        
        st.divider()

        st.write("# Step 12.1 – Table Schema Inspection")

        if st.session_state.tables:

            for table_name, df in st.session_state.tables.items():

                with st.expander(f"📊 {table_name}"):

                    st.write("### Table Shape")

                    st.write(
                        f"Rows: {df.shape[0]} | "
                        f"Columns: {df.shape[1]}"
                    )

                    st.write("### Column Names and Data Types")

                    schema_df = pd.DataFrame({
                        "Column Name": df.columns,
                        "Data Type": df.dtypes.astype(str).values,
                        "Missing Values": df.isnull().sum().values
                    })

                    st.dataframe(
                        schema_df,
                        use_container_width=True,
                        hide_index=True
                    )

                    st.write("### Sample Data")

                    st.dataframe(
                        df.head(3),
                        use_container_width=True
                    )
    
    

        # if st.session_state.relationships:

        #     st.success(
        #         f"{len(st.session_state.relationships)} possible relationships found."
        #     )

        #     relationship_df = pd.DataFrame(
        #         st.session_state.relationships
        #     )

        #     st.dataframe(
        #         relationship_df,
        #         use_container_width=True
        #     )

        # else:

        #     st.info(
        #         "Click Detect Relationships to find possible table connections."
        #     )

    

# elif menu == "📁 Upload Dataset":

#     st.title("📁 Upload Dataset")

#     st.write(
#         "Upload your Excel or CSV file."
#     )

#     uploaded_file = st.file_uploader(
#         "Choose  CSV or Excel files",
#         type=["csv", "xlsx", "xlsm"],
#         accept_multiple_files=True,
#         max_upload_size=50
#     )

#     if uploaded_file is not None:

#         file_name = uploaded_file.name

#         file_bytes = uploaded_file.getvalue()

#         # Reset old dataset when new file is selected

#         if st.session_state.selected_file_name != file_name:

#             st.session_state.dataset = None

#             st.session_state.dataset_name = None

#             st.session_state.cleaned_dataset = None

#             st.session_state.cleaning_summary = None

#             st.session_state.outlier_report = None

#             st.session_state.ai_insights_result = None

#             st.session_state.selected_file_name = file_name

#             if "sheet_choice" in st.session_state:
#                 del st.session_state["sheet_choice"]

#         st.success(f"Selected File: {file_name}")

#         st.write(
#             f"File Size: {uploaded_file.size / 1024:.2f} KB"
#         )

#         selected_sheet = None

#         # Excel worksheet selection

#         if file_name.lower().endswith(".xlsx"):

#             sheet_names = get_excel_sheet_names(
#                 file_name,
#                 file_bytes
#             )

#             if not sheet_names:

#                 st.error("No worksheets found.")

#             else:

#                 selected_sheet = st.selectbox(
#                     "Select Excel Worksheet",
#                     sheet_names,
#                     key="sheet_choice"
#                 )

#         # Load dataset

#         if st.button("Load Dataset", type="primary"):

#             try:
                
#                 with st.spinner("Loading your dataset... Please wait."):

#                     df = load_dataset(
#                         file_name,
#                         file_bytes,
#                         selected_sheet
#                     )
                
#                 if df.empty:
#                     st.error("Uploaded dataset is empty")

#                 elif df.shape[1] == 0:

#                     st.error("Dataset has no columns.")

#                 else:
                    
#                     if df.columns.duplicated().any():
#                         st.warning(
#                             "Duplicate column names detected"
#                             "Please check your dataset"
#                         )

#                     st.session_state.dataset = df

#                     st.session_state.dataset_name = file_name

#                     st.success("Dataset loaded successfully!")

#                     st.rerun()

#             except Exception as e:
                
#                     st.error(
#             "Unable to load your dataset. "
#             "Please check your file format and try again."
#         )

#                     with st.expander("Technical Error Details"):
#                         st.exception(e)
            

#     if st.session_state.dataset is not None:

#         st.success(
#             f"Currently loaded: {st.session_state.dataset_name}"
#         )


# ----------------------------------
# DATA PREVIEW
# ----------------------------------

elif menu == "📋 Data Preview":

    st.title("📋 Data Preview")

    df = st.session_state.dataset

    if df is None:

        st.warning("Please upload a dataset first.")

        st.button(
            "Go to Upload",
            on_click=navigate,
            args=("📁 Upload Dataset",)
        )

    else:

        st.subheader("Dataset Information")

        profile = get_profile(df)

        # KPI cards

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Total Rows",
            profile["total_rows"]
        )

        col2.metric(
            "Total Columns",
            profile["total_columns"]
        )

        col3.metric(
            "Missing Values",
            profile["total_missing"]
        )

        col4.metric(
            "Duplicate Rows",
            profile["duplicate_rows"]
        )

        st.divider()

        

        
        # Dataset Preview

        st.subheader("Dataset Preview")

        # Select columns
        search_columns = st.multiselect(
        "Select columns to display and search",
        options=df.columns.tolist(),
        default=df.columns.tolist(),
        key="preview_columns"
        )

        # Search box
        search_query = st.text_input(
        "Search in dataset",
        placeholder="Enter a value to search...",
        key="preview_search"
        )

        # Number of rows
        rows_to_display = st.number_input(
        "Number of rows to display",
        min_value=1,
        max_value=max(1, len(df)),
        value=min(100, max(1, len(df))),
        step=10,
        key="preview_rows"
        )

        # Apply search
        filtered_df = df.copy()

        if search_query and search_columns:

            search_mask = (
             filtered_df[search_columns]
             .astype("string")
             .apply(
                lambda column: column.str.contains(
                    search_query,
                    case=False,
                    na=False,
                    regex=False
                )
            )
             .any(axis=1)
            )

            filtered_df = filtered_df[search_mask]

        elif search_query and not search_columns:

          st.warning("Please select at least one column to search.")

        # Display result
        st.caption(f"Showing {min(len(filtered_df), int(rows_to_display))} of {len(filtered_df)} matching rows")

        if search_columns:

            st.dataframe(
              filtered_df[search_columns].head(int(rows_to_display)),
              use_container_width=True,
              height=350
            )

        else:

           st.info("Please select columns to display.")


        # Data types

        st.subheader("Column Data Types")

        st.dataframe(
            profile["data_types"],
            use_container_width=True,
            hide_index=True
        )

        # Missing values

        st.subheader("Missing Values Report")

        st.dataframe(
            profile["missing_table"],
            use_container_width=True,
            hide_index=True
        )

        # Column categories

        col1, col2 = st.columns(2)

        with col1:

            st.subheader("Numerical Columns")

            st.write(
                profile["numeric_columns"]
            )

        with col2:

            st.subheader("Categorical Columns")

            st.write(
                profile["categorical_columns"]
            )

        # Numerical summary

        st.subheader("Numerical Statistics")

        if not profile["numeric_summary"].empty:

            st.dataframe(
                profile["numeric_summary"],
                use_container_width=True,
                hide_index=True
            )

        else:

            st.info("No numerical columns found.")


# ----------------------------------
# FUTURE MODULES
# ----------------------------------


elif menu == "🧹 Data Cleaning":

    st.title("🧹 Smart Data Cleaning")

    df = st.session_state.dataset

    if df is None:

        st.warning("Please upload a dataset first.")

    else:

        st.write("Analyze and clean your uploaded dataset.")

        # Original dataset

        st.subheader("Original Data Quality")

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Rows", len(df))

        col2.metric(
            "Missing Values",
            int(df.isna().sum().sum())
        )

        col3.metric(
            "Duplicate Rows",
            int(df.duplicated().sum())
        )

        st.divider()

        # Cleaning options

        st.subheader("Cleaning Options")

        col1, col2 = st.columns(2)

        with col1:

            numeric_strategy = st.selectbox(
                "Numeric Missing Values",
                ["median", "mean", "zero", "keep"]
            )

        with col2:

            categorical_strategy = st.selectbox(
                "Categorical Missing Values",
                ["mode", "unknown", "keep"]
            )

        remove_duplicate = st.checkbox(
            "Remove exact duplicate rows",
            value=True
        )

        type_column = st.selectbox(
            "Select column for type correction",
            ["None"] + df.columns.tolist()
        )

        target_type = None

        if type_column != "None":

            target_type = st.selectbox(
                "Convert selected column to",
                ["Numeric", "Datetime"]
            )

        st.info(
            "Text whitespace will be cleaned automatically. "
            "Outliers will only be detected, not removed."
        )

        # Run cleaning

        if st.button("Run Data Cleaning", type="primary"):

            try:
                
                with st.spinner("Cleaning your dataset... Please wait."):

                    cleaned_df, summary, outliers = clean_dataset(
                        df,
                        numeric_strategy,
                        categorical_strategy,
                        remove_duplicate,
                        None if type_column == "None" else type_column,
                        target_type
                    )

                st.session_state.cleaned_dataset = cleaned_df

                st.session_state.cleaning_summary = summary

                st.session_state.outlier_report = outliers

                st.success("Data cleaning completed!")

            except Exception as e:
                
                st.error(
                 "Data cleaning failed. Please check your cleaning options."
                )

                with st.expander("Technical Error Details"):
                    st.exception(e)
                    

        # Cleaning results

        cleaned_df = st.session_state.cleaned_dataset

        summary = st.session_state.cleaning_summary

        if cleaned_df is not None and summary is not None:

            st.divider()

            st.subheader("Cleaning Results")

            col1, col2, col3, col4 = st.columns(4)

            col1.metric(
                "Original Rows",
                summary["original_rows"]
            )

            col2.metric(
                "Cleaned Rows",
                summary["cleaned_rows"]
            )

            col3.metric(
                "Duplicates Removed",
                summary["duplicates_removed"]
            )

            col4.metric(
                "Remaining Missing",
                summary["remaining_missing"]
            )

            st.write("")

            st.metric(
                "Missing Values Filled",
                summary["missing_values_filled"]
            )

            st.metric(
                "Type Conversion Failures",
                summary["conversion_failures"]
            )

            st.subheader("Before vs After")

            comparison = pd.DataFrame({

                "Metric": [
                    "Total Rows",
                    "Missing Values",
                    "Duplicate Rows"
                ],

                "Before Cleaning": [
                    len(df),
                    int(df.isna().sum().sum()),
                    int(df.duplicated().sum())
                ],

                "After Cleaning": [
                    len(cleaned_df),
                    int(cleaned_df.isna().sum().sum()),
                    int(cleaned_df.duplicated().sum())
                ]

            })

            st.dataframe(
                comparison,
                use_container_width=True,
                hide_index=True
            )

            st.subheader("Outlier Detection Report")

            outlier_report = st.session_state.get(
                "outlier_report",
                pd.DataFrame()
            )

            if not outlier_report.empty:

                st.dataframe(
                    outlier_report,
                    use_container_width=True,
                    hide_index=True
                )

            else:

                st.info("No outliers detected by the IQR method.")

            st.subheader("Cleaned Dataset Preview")

            st.dataframe(
                cleaned_df.head(100),
                use_container_width=True
            )

            # Download CSV

            csv_data = cleaned_df.to_csv(
                index=False
            ).encode("utf-8-sig")

            st.download_button(
                "Download Cleaned CSV",
                data=csv_data,
                file_name="cleaned_dataset.csv",
                mime="text/csv"
            )

            # Download Excel

            excel_buffer = BytesIO()

            with pd.ExcelWriter(
                excel_buffer,
                engine="xlsxwriter"
            ) as writer:

                cleaned_df.to_excel(
                    writer,
                    index=False,
                    sheet_name="Cleaned Data"
                )

            st.download_button(
                "Download Cleaned Excel",
                data=excel_buffer.getvalue(),
                file_name="cleaned_dataset.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )


elif menu == "📊 Data Analysis":

    st.title("📊 Smart Data Analysis")

    if st.session_state.get("dataset") is None:
        st.warning("Please upload a dataset first.")

    else:

        df = st.session_state.get("cleaned_dataset")

        if df is None:
            df = st.session_state.dataset

        st.subheader("Dataset Overview")

        summary = get_analysis_summary(df)

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Rows", summary["total_rows"])
        col2.metric("Total Columns", summary["total_columns"])
        col3.metric("Missing Values", summary["total_missing"])

        col4, col5, col6 = st.columns(3)

        col4.metric("Numeric Columns", summary["numeric_columns"])
        col5.metric("Categorical Columns", summary["categorical_columns"])
        col6.metric("Duplicate Rows", summary["duplicate_rows"])

        st.divider()

        st.subheader("Numeric Analysis")

        numeric_result = get_numeric_analysis(df)

        if not numeric_result.empty:
            st.dataframe(numeric_result, use_container_width=True)
        else:
            st.info("No numeric columns found.")

        st.divider()

        st.subheader("Categorical Analysis")

        categorical_result = get_categorical_analysis(df)

        if not categorical_result.empty:
            st.dataframe(categorical_result, use_container_width=True)
        else:
            st.info("No categorical columns found.")

        st.divider()

        st.subheader("Top 5 Values Analysis")

        selected_column = st.selectbox(
            "Select a column",
            df.columns.tolist()
        )

        top_values = get_top_values(df, selected_column)

        if not top_values.empty:

            st.dataframe(top_values, use_container_width=True)

            fig = px.bar(
                top_values,
                x=selected_column,
                y="Count",
                title=f"Top Values: {selected_column}"
            )

            st.plotly_chart(fig, use_container_width=True)

        st.divider()

        st.subheader("Correlation Analysis")

        correlation = get_correlation_analysis(df)

        if not correlation.empty:

            fig = px.imshow(
                correlation,
                text_auto=True,
                aspect="auto",
                title="Correlation Heatmap"
            )

            st.plotly_chart(fig, use_container_width=True)

        else:
            st.info("At least two numeric columns are required.")

        st.divider()

        st.subheader("Automatic Business Insights")

        insights = generate_business_insights(df)

        for i, insight in enumerate(insights, start=1):
            st.write(f"{i}. {insight}")


elif menu == "💡 AI Insights":

    st.title("💡 AI-Powered Business Insights")

    st.write(
        "Generate business insights and recommendations "
        "from your uploaded dataset."
    )

    if st.session_state.get("dataset") is None:

        st.warning("Please upload a dataset first.")

    else:

        df = st.session_state.get("cleaned_dataset")

        if df is None:
            df = st.session_state.dataset

        st.info(
            f"Dataset ready: {df.shape[0]} rows "
            f"and {df.shape[1]} columns"
        )

        st.warning(
            "Insights are generated from your uploaded dataset using the "
            "current analysis module. Review sensitive data before sharing reports."
        )

        if st.button("Generate AI Business Insights"):

            with st.spinner(
                "AI is analyzing your dataset..."
            ):

                try:

                    ai_result = generate_ai_insights(df)

                    st.session_state.ai_insights_result = ai_result

                except Exception as e:

                    st.error(f"AI Analysis Error: {e}")

        
        if st.session_state.get("ai_insights_result"):

             st.divider()

             st.subheader("📊 AI Analysis Report")

             total_rows = len(df)
             total_columns = len(df.columns)
             missing_values = int(df.isnull().sum().sum())
             duplicate_rows = int(df.duplicated().sum())

             col1, col2, col3, col4 = st.columns(4)

             with col1:
               st.metric("Total Rows", f"{total_rows:,}")

             with col2:
                st.metric("Total Columns", total_columns)

             with col3:
                st.metric("Missing Values", f"{missing_values:,}")

             with col4:
                st.metric("Duplicate Rows", f"{duplicate_rows:,}")

             st.divider()

             st.subheader("📋 Business Insights Report")

             st.markdown(
                st.session_state.ai_insights_result
            )

             st.divider()

             st.subheader("📥 Download Your Report")

             report_text = st.session_state.ai_insights_result

             col1, col2 = st.columns(2)

             with col1:
               st.download_button(
                    "Download Markdown",
                     data=report_text,
                     file_name="business_insights_report.md",
                    mime="text/markdown"
                )

             with col2:
                pdf_data = create_pdf_report(report_text)

                st.download_button(
                    "Download PDF Report",
                    data=pdf_data,
                    file_name="business_insights_report.pdf",
                    mime="application/pdf"
                )
    




# elif menu == "🤖 Ask AI":

#     st.title("🤖 Chat With Your Dataset")

#     st.write(
#         "Ask questions about your uploaded tables "
#         "using your free local AI model."
#     )

#     tables = st.session_state.get("tables", {})

#     df = st.session_state.get("cleaned_dataset")

#     if df is None:
#         df = st.session_state.get("dataset")

#     if not tables and df is None:

#         st.warning("Please upload a dataset first.")

#     else:

#         if "chat_history" not in st.session_state:
#             st.session_state.chat_history = []

#         col1, col2 = st.columns([3, 1])

#         with col1:

#             if tables:

#                 st.info(
#                     f"Local AI ready | "
#                     f"{len(tables)} tables available"
#                 )

#             else:

#                 st.info(
#                     f"Dataset: {df.shape[0]:,} rows × "
#                     f"{df.shape[1]} columns"
#                 )

#         with col2:

#             if st.button("Clear Chat"):

#                 st.session_state.chat_history = []
#                 st.rerun()

#         st.caption(
#             "AI runs locally through Ollama. "
#             "Your uploaded data is not sent to OpenAI."
#         )

#         if tables:

#             st.warning(
#                 "Current version provides table structure "
#                 "and sample rows to AI. Exact business "
#                 "calculations will be added in the next step."
#             )

#         st.divider()

#         # Suggested Questions

#         st.subheader("Suggested Questions")

#         suggested_questions = [

#             "List all available tables and their columns.",

#             "Which tables appear to be related?",

#             "Which table contains customer information?",

#             "What information is available for sales analysis?",

#             "Explain the structure of my uploaded data."

#         ]

#         selected_question = st.selectbox(
#             "Choose a question",
#             suggested_questions,
#             key="local_ai_suggested_question"
#         )

#         ask_suggested = st.button(
#             "Ask Suggested Question",
#             key="local_ai_ask_button"
#         )

#         # Custom Question Input

#         question = st.chat_input(
#             "Ask anything about your uploaded tables..."
#         )

#         if ask_suggested:
#             question = selected_question

#         # Display Chat History

#         for message in st.session_state.chat_history:

#             with st.chat_message(message["role"]):

#                 st.markdown(message["content"])

#         # Generate Answer

#         if question:

#             st.session_state.chat_history.append({
#                 "role": "user",
#                 "content": question
#             })

#             try:

#                 with st.spinner(
#                     "Local AI is analyzing your data..."
#                 ):

#                     if tables:

#                         answer = ask_multi_table_ai(
#                             question,
#                             tables,
#                             st.session_state.confirmed_relationships
#                         )

#                     else:

#                         answer = answer_dataset_question(
#                             df,
#                             question
#                         )

#             except Exception as e:

#                 answer = (
#                     "Unable to generate AI response. "
#                     f"Technical Error: {str(e)}"
#                 )

#             st.session_state.chat_history.append({
#                 "role": "assistant",
#                 "content": answer
#             })

#             st.rerun()



elif menu == "🤖 Ask AI":

    st.title("🤖 AI Business Analyst")

    st.write(
        "Ask business questions about your uploaded data "
        "using natural language."
    )

    tables = st.session_state.get("tables", {})

    df = st.session_state.get("cleaned_dataset")

    if df is None:
        df = st.session_state.get("dataset")

    if not tables and df is None:

        st.warning("Please upload a dataset first.")

    else:

        if "chat_history" not in st.session_state:
            st.session_state.chat_history = []

        # AI connection status
        status = get_ollama_status()

        status_col1, status_col2 = st.columns(2)

        with status_col1:

            if status["connected"] and status["model_available"]:
                st.success(
                    f"Local AI connected: {MODEL_NAME if 'MODEL_NAME' in globals() else 'llama3.2'}"
                )

            elif status["connected"]:
                st.warning(
                    "Ollama is running, but llama3.2 is not installed."
                )

            else:
                st.warning(
                    "Ollama is not connected. "
                    "Python calculations will still work."
                )

        with status_col2:

            if tables:
                st.metric("Available Tables", len(tables))
            else:
                st.metric("Dataset Rows", f"{len(df):,}")

        st.caption(
            "Calculations are performed using Python. "
            "Ollama explains verified results locally."
        )

        # Chat controls
        if st.button(
            "Clear Chat History",
            key="clear_business_chat"
        ):
            st.session_state.chat_history = []
            st.rerun()

        st.divider()

        # Suggested questions
        st.subheader("Suggested Business Questions")

        suggested_questions = [
            "What is the total revenue?",
            "What is the average price?",
            "Which category has the highest revenue?",
            "Show sales by category.",
            "How many rows are in the Orders table?",
            "Show missing values in Customers.",
            "Show duplicate rows in Orders.",
            "List all available tables and columns."
        ]

        selected_question = st.selectbox(
            "Choose a suggested question",
            suggested_questions,
            key="business_question_suggestion"
        )

        if st.button(
            "Ask Selected Question",
            key="ask_selected_business_question"
        ):
            st.session_state.pending_business_question = (
                selected_question
            )

        # Custom question
        custom_question = st.chat_input(
            "Ask a question about your business data..."
        )

        if custom_question:
            st.session_state.pending_business_question = (
                custom_question.strip()
            )

        # Display existing messages
        for message in st.session_state.chat_history:

            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        # Process pending question only once
        question = st.session_state.pop(
            "pending_business_question",
            None
        )

        if question:

            st.session_state.chat_history.append({
                "role": "user",
                "content": question
            })

            try:

                with st.spinner(
                    "Analyzing data and preparing business answer..."
                ):

                    if tables:

                        answer = ask_multi_table_ai(
                            question,
                            tables,
                            st.session_state.get(
                                "confirmed_relationships",
                                []
                            )
                        )

                    else:

                        answer = answer_dataset_question(
                            df,
                            question
                        )

            except Exception as error:

                answer = (
                    "Unable to process this question.\n\n"
                    f"Technical details: {error}"
                )

            st.session_state.chat_history.append({
                "role": "assistant",
                "content": answer
            })

            st.rerun()

# elif menu == "📈 Multi-Table Dashboard":

#     tables = st.session_state.get("tables", {})

#     show_multi_table_dashboard(tables)
    
    
    

elif menu == "📉 Regression Analysis":

    st.title("📉 Machine Learning - Regression")

    st.write(
        "Train regression models and predict numerical values "
        "using your uploaded dataset."
    )

    # --------------------------------
    # 1. SELECT DATASET
    # --------------------------------

    available_tables = st.session_state.get("tables", {})

    if available_tables:

        table_names = list(available_tables.keys())

        selected_table = st.selectbox(
            "Select Dataset",
            table_names,
            key="regression_table"
        )

        df = available_tables[selected_table].copy()

    else:

        df = st.session_state.get("cleaned_dataset")

        if df is None:
            df = st.session_state.get("dataset")

        if df is None:
            df = pd.DataFrame()

    if df.empty:

        st.warning(
            "Please upload a dataset before using Regression."
        )

    else:

        st.write("### Dataset Information")

        col1, col2, col3 = st.columns(3)

        col1.metric("Rows", f"{len(df):,}")
        col2.metric("Columns", len(df.columns))
        col3.metric(
            "Numeric Columns",
            len(df.select_dtypes(include="number").columns)
        )

        st.divider()

        # --------------------------------
        # 2. TARGET SELECTION
        # --------------------------------

        numeric_columns = (
            df.select_dtypes(include="number").columns.tolist()
        )

        if not numeric_columns:

            st.warning(
                "Regression requires at least one numerical "
                "target column."
            )

        else:

            st.write("### Step 1: Select Target")

            target_column = st.selectbox(
                "What do you want to predict?",
                numeric_columns,
                key="regression_target"
            )

            # --------------------------------
            # 3. FEATURE SELECTION
            # --------------------------------

            st.write("### Step 2: Select Features")

            available_features = [
                col for col in df.columns
                if col != target_column
            ]

            selected_features = st.multiselect(
                "Select input features",
                options=available_features,
                default=available_features,
                key="regression_features"
            )

            st.caption(
                "Avoid selecting columns that directly reveal the "
                "target, such as a final total calculated from it."
            )

            # --------------------------------
            # 4. TEST SIZE
            # --------------------------------

            test_size = st.slider(
                "Test Data Percentage",
                min_value=10,
                max_value=40,
                value=20,
                step=5,
                key="regression_test_size"
            )

            st.info(
                f"Training data: {100 - test_size}% | "
                f"Testing data: {test_size}%"
            )

            # --------------------------------
            # 5. TRAIN MODELS
            # --------------------------------

            if st.button(
                "Train Regression Models",
                type="primary",
                use_container_width=True,
                key="train_regression_models"
            ):

                if not selected_features:

                    st.error(
                        "Please select at least one feature."
                    )

                else:

                    try:

                        with st.spinner(
                            "Training regression models..."
                        ):

                            result = train_regression_models(
                                df=df,
                                target_column=target_column,
                                feature_columns=selected_features,
                                test_size=test_size / 100
                            )

                        st.session_state[
                            "regression_result"
                        ] = result

                        st.session_state[
                            "regression_config"
                        ] = {
                            "table": selected_table
                            if available_tables
                            else st.session_state.get("dataset_name"),
                            "target": target_column,
                            "features": selected_features,
                            "test_size": test_size
                        }

                        st.success(
                            "Regression model training completed!"
                        )

                    except Exception as error:

                        st.session_state[
                            "regression_result"
                        ] = None

                        st.error(
                            "Regression training failed."
                        )

                        with st.expander(
                            "Technical Error Details"
                        ):
                            st.exception(error)

            # --------------------------------
            # 6. DISPLAY RESULTS
            # --------------------------------

            result = st.session_state.get(
                "regression_result"
            )

            saved_config = st.session_state.get(
                "regression_config"
            )

            current_config = {
                "table": selected_table
                if available_tables
                else st.session_state.get("dataset_name"),
                "target": target_column,
                "features": selected_features,
                "test_size": test_size
            }

            if result is not None and saved_config == current_config:

                st.divider()

                st.write("## Best Regression Model")

                st.success(
                    f"Best Model: {result['best_model_name']}"
                )

                metrics = result["best_metrics"]

                m1, m2, m3 = st.columns(3)

                m1.metric(
                    "MAE",
                    f"{metrics['mae']:,.3f}"
                )

                m2.metric(
                    "RMSE",
                    f"{metrics['rmse']:,.3f}"
                )

                m3.metric(
                    "R² Score",
                    f"{metrics['r2']:.4f}"
                )

                st.caption(
                    "Lower MAE and RMSE are generally better. "
                    "R² closer to 1 indicates a better fit, but "
                    "always evaluate results in business context."
                )

                st.divider()

                # Model comparison

                st.write("## Model Comparison")

                st.dataframe(
                    result["comparison"],
                    use_container_width=True,
                    hide_index=True
                )

                # Training information

                st.write("## Training Information")

                info1, info2, info3 = st.columns(3)

                info1.metric(
                    "Valid Rows",
                    f"{result['valid_rows']:,}"
                )

                info2.metric(
                    "Training Rows",
                    f"{result['train_rows']:,}"
                )

                info3.metric(
                    "Testing Rows",
                    f"{result['test_rows']:,}"
                )

                st.write(
                    "Rows dropped due to missing/invalid target:",
                    result["dropped_target_rows"]
                )

                st.write("### Feature Information")

                st.write(
                    "**Numerical Features:**",
                    result["feature_info"]["numeric_columns"]
                )

                st.write(
                    "**Categorical Features:**",
                    result["feature_info"]["categorical_columns"]
                )

                # Actual vs predicted

                st.divider()

                st.write("## Actual vs Predicted Values")

                prediction_df = result["predictions"]

                st.dataframe(
                    prediction_df.head(100),
                    use_container_width=True
                )

                fig = px.scatter(
                    prediction_df,
                    x="Actual",
                    y="Predicted",
                    title="Actual vs Predicted"
                )

                minimum = min(
                    prediction_df["Actual"].min(),
                    prediction_df["Predicted"].min()
                )

                maximum = max(
                    prediction_df["Actual"].max(),
                    prediction_df["Predicted"].max()
                )

                fig.add_shape(
                    type="line",
                    x0=minimum,
                    y0=minimum,
                    x1=maximum,
                    y1=maximum,
                    line=dict(
                        dash="dash"
                    )
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

                # Download predictions

                st.download_button(
                    "Download Prediction Results CSV",
                    data=prediction_df.to_csv(
                        index=True
                    ).encode("utf-8-sig"),
                    file_name="regression_predictions.csv",
                    mime="text/csv",
                    use_container_width=True
                )

            elif result is not None:

                st.info(
                    "Your dataset or model settings changed. "
                    "Train the models again to see updated results."
                )






elif menu == "🧠 Classification Analysis":

    st.title("🧠 Machine Learning - Classification")

    st.write(
        "Train classification models to predict "
        "categories from your dataset."
    )

    # --------------------------------
    # 1. SELECT DATASET
    # --------------------------------

    available_tables = st.session_state.get(
        "tables", {}
    )

    selected_table = None

    if available_tables:

        selected_table = st.selectbox(
            "Select Dataset",
            list(available_tables.keys()),
            key="classification_table"
        )

        df = available_tables[selected_table].copy()

    else:

        df = st.session_state.get("cleaned_dataset")

        if df is None:
            df = st.session_state.get("dataset")

        if df is None:
            df = pd.DataFrame()

    if df.empty:

        st.warning(
            "Please upload a dataset before using Classification."
        )

    else:

        # --------------------------------
        # 2. DATASET OVERVIEW
        # --------------------------------

        st.write("## Dataset Information")

        c1, c2, c3 = st.columns(3)

        c1.metric("Rows", f"{len(df):,}")
        c2.metric("Columns", len(df.columns))
        c3.metric(
            "Categorical Columns",
            len(
                df.select_dtypes(
                    include=["object", "category", "bool"]
                ).columns
            )
        )

        st.divider()

        # --------------------------------
        # 3. TARGET SELECTION
        # --------------------------------

        st.write("## Step 1: Select Target Column")

        target_column = st.selectbox(
            "Which category do you want to predict?",
            df.columns.tolist(),
            key="classification_target"
        )

        target_preview = df[target_column].dropna()

        st.write("### Target Class Distribution")

        class_distribution = (
            target_preview.astype(str)
            .value_counts()
            .rename_axis("Class")
            .reset_index(name="Records")
        )

        st.dataframe(
            class_distribution,
            use_container_width=True,
            hide_index=True
        )

        st.caption(
            "Check whether classes are highly imbalanced "
            "before training."
        )

        # --------------------------------
        # 4. FEATURE SELECTION
        # --------------------------------

        st.write("## Step 2: Select Features")

        available_features = [
            col for col in df.columns
            if col != target_column
        ]

        selected_features = st.multiselect(
            "Select input features",
            options=available_features,
            default=available_features,
            key="classification_features"
        )

        st.caption(
            "Do not select columns that directly reveal the target."
        )

        # --------------------------------
        # 5. TEST SIZE
        # --------------------------------

        test_size = st.slider(
            "Test Data Percentage",
            min_value=10,
            max_value=40,
            value=20,
            step=5,
            key="classification_test_size"
        )

        st.info(
            f"Training data: {100 - test_size}% | "
            f"Testing data: {test_size}%"
        )

        # --------------------------------
        # 6. TRAIN MODELS
        # --------------------------------

        if st.button(
            "Train Classification Models",
            type="primary",
            use_container_width=True,
            key="train_classification_models"
        ):

            if not selected_features:

                st.error(
                    "Please select at least one feature."
                )

            else:

                try:

                    with st.spinner(
                        "Training classification models..."
                    ):

                        result = train_classification_models(
                            df=df,
                            target_column=target_column,
                            feature_columns=selected_features,
                            test_size=test_size / 100
                        )

                    st.session_state[
                        "classification_result"
                    ] = result

                    st.session_state[
                        "classification_config"
                    ] = {
                        "table": selected_table
                        if selected_table is not None
                        else st.session_state.get("dataset_name"),
                        "target": target_column,
                        "features": selected_features,
                        "test_size": test_size
                    }

                    st.success(
                        "Classification training completed!"
                    )

                except Exception as error:

                    st.session_state[
                        "classification_result"
                    ] = None

                    st.error(
                        "Classification training failed."
                    )

                    with st.expander(
                        "Technical Error Details"
                    ):
                        st.exception(error)

        # --------------------------------
        # 7. DISPLAY RESULTS
        # --------------------------------

        result = st.session_state.get(
            "classification_result"
        )

        saved_config = st.session_state.get(
            "classification_config"
        )

        current_config = {
            "table": selected_table
            if selected_table is not None
            else st.session_state.get("dataset_name"),
            "target": target_column,
            "features": selected_features,
            "test_size": test_size
        }

        if result is not None and saved_config == current_config:

            st.divider()

            st.write("## Best Classification Model")

            st.success(
                f"Best Model: {result['best_model_name']}"
            )

            metrics = result["best_metrics"]

            m1, m2, m3 = st.columns(3)

            m1.metric(
                "Accuracy",
                f"{metrics['accuracy']:.2%}"
            )

            m2.metric(
                "Precision",
                f"{metrics['precision']:.2%}"
            )

            m3.metric(
                "Recall",
                f"{metrics['recall']:.2%}"
            )

            m4, m5 = st.columns(2)

            m4.metric(
                "Weighted F1",
                f"{metrics['f1_weighted']:.4f}"
            )

            m5.metric(
                "Macro F1",
                f"{metrics['f1_macro']:.4f}"
            )

            st.caption(
                "Best model is selected using weighted F1-score, "
                "with accuracy as a tie-breaker."
            )

            st.divider()

            # Model comparison

            st.write("## Model Comparison")

            st.dataframe(
                result["comparison"],
                use_container_width=True,
                hide_index=True
            )

            # Training information

            st.write("## Training Information")

            i1, i2, i3 = st.columns(3)

            i1.metric(
                "Valid Rows",
                f"{result['valid_rows']:,}"
            )

            i2.metric(
                "Training Rows",
                f"{result['train_rows']:,}"
            )

            i3.metric(
                "Testing Rows",
                f"{result['test_rows']:,}"
            )

            st.write(
                "Rows removed due to missing target:",
                result["dropped_target_rows"]
            )

            # Confusion matrix

            st.divider()

            st.write("## Confusion Matrix")

            confusion_df = result["confusion_matrix"]

            st.dataframe(
                confusion_df,
                use_container_width=True
            )

            fig = px.imshow(
                confusion_df,
                text_auto=True,
                aspect="auto",
                title="Confusion Matrix"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

            # Classification report

            st.write("## Classification Report")

            st.dataframe(
                result["classification_report"],
                use_container_width=True
            )

            # Actual vs predicted

            st.divider()

            st.write("## Actual vs Predicted")

            prediction_df = result["predictions"]

            st.dataframe(
                prediction_df.head(100),
                use_container_width=True
            )

            # Download predictions

            st.download_button(
                "Download Classification Predictions CSV",
                data=prediction_df.to_csv(
                    index=True
                ).encode("utf-8-sig"),
                file_name="classification_predictions.csv",
                mime="text/csv",
                use_container_width=True
            )

            # Download model comparison

            st.download_button(
                "Download Model Comparison CSV",
                data=result["comparison"].to_csv(
                    index=False
                ).encode("utf-8-sig"),
                file_name="classification_model_comparison.csv",
                mime="text/csv",
                use_container_width=True
            )

        elif result is not None:

            st.info(
                "Dataset or settings changed. "
                "Train the models again to refresh results."
            )




elif menu == "🔵 Clustering Analysis":

    st.title("🔵 Clustering Analysis")

    st.write(
        "Discover hidden groups and patterns in your dataset "
        "using K-Means clustering."
    )

    tables = st.session_state.get("tables", {})

    # Support both multi-table and single-dataset mode.
    if not tables:
        single_df = st.session_state.get("cleaned_dataset")

        if single_df is None:
            single_df = st.session_state.get("dataset")

        if isinstance(single_df, pd.DataFrame):
            tables = {"Dataset": single_df}

    if not tables:
        st.warning("Please upload a dataset first.")
        st.stop()

    table_name = st.selectbox(
        "Select Dataset",
        list(tables.keys())
    )

    df = tables[table_name]

    if not isinstance(df, pd.DataFrame) or df.empty:
        st.warning("Selected dataset is empty or invalid.")
        st.stop()

    st.subheader("Dataset Information")

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Rows", f"{len(df):,}")
    col2.metric("Total Columns", len(df.columns))
    col3.metric(
        "Missing Values",
        f"{int(df.isna().sum().sum()):,}"
    )

    st.divider()

    st.subheader("1. Select Features")

    st.info(
        "Clustering does not require a target column. "
        "Select the columns that should be used to discover groups."
    )

    selected_features = st.multiselect(
        "Choose feature columns",
        options=df.columns.tolist(),
        default=df.columns.tolist()
    )

    st.divider()

    st.subheader("2. Configure Clustering")

    n_clusters = st.slider(
        "Number of Clusters (K)",
        min_value=2,
        max_value=min(10, len(df) - 1),
        value=min(3, len(df) - 1),
        help="Choose how many groups K-Means should create."
    )

    random_state = st.number_input(
        "Random State",
        min_value=0,
        max_value=10000,
        value=42
    )

    if st.button("Run Clustering", type="primary"):

        try:
            with st.spinner("Training K-Means model..."):

                output = run_kmeans_clustering(
                    df=df,
                    feature_columns=selected_features,
                    n_clusters=n_clusters,
                    random_state=int(random_state)
                )

            st.session_state["clustering_result"] = output
            st.session_state["clustering_table_name"] = table_name

            st.success("Clustering completed successfully!")

        except Exception as e:
            st.error(f"Clustering failed: {str(e)}")

    output = st.session_state.get("clustering_result")

    if (
        output is not None
        and st.session_state.get("clustering_table_name") == table_name
    ):

        st.divider()
        st.subheader("3. Clustering Results")

        metric1, metric2, metric3 = st.columns(3)

        metric1.metric(
            "Clusters Created",
            output["n_clusters"]
        )

        metric2.metric(
            "Inertia",
            f"{output['inertia']:,.2f}"
        )

        silhouette = output["silhouette_score"]

        metric3.metric(
            "Silhouette Score",
            (
                f"{silhouette:.3f}"
                if silhouette is not None
                else "Not Available"
            )
        )

        st.caption(
            "Silhouette score closer to 1 generally indicates "
            "better-separated clusters. It is not a guarantee "
            "that the groups are meaningful."
        )

        st.divider()

        st.subheader("4. Cluster Distribution")

        st.dataframe(
            output["cluster_counts"],
            use_container_width=True
        )

        st.bar_chart(
            output["cluster_counts"].set_index("Cluster")["Rows"]
        )

        st.divider()

        st.subheader("5. Cluster Profile")

        st.write(
            "This table summarizes the average numeric values "
            "and most common categorical values in each cluster."
        )

        st.dataframe(
            output["cluster_profile"],
            use_container_width=True
        )

        st.divider()

        st.subheader("6. Cluster Visualization")

        numeric_features = output["numeric_columns"]

        if len(numeric_features) >= 2:

            x_axis = st.selectbox(
                "X Axis",
                numeric_features,
                index=0
            )

            y_axis = st.selectbox(
                "Y Axis",
                numeric_features,
                index=1
            )

            chart_df = output["results"].copy()
            chart_df["Cluster"] = chart_df["Cluster"].astype(str)

            fig = px.scatter(
                chart_df,
                x=x_axis,
                y=y_axis,
                color="Cluster",
                title="K-Means Cluster Visualization",
                hover_data=["Cluster"]
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        else:
            st.info(
                "At least two numeric features are needed "
                "for a two-dimensional scatter plot."
            )

        st.divider()

        st.subheader("7. Cluster Assignments")

        st.dataframe(
            output["results"].head(500),
            use_container_width=True
        )

        csv_data = output["results"].to_csv(index=False).encode("utf-8")

        st.download_button(
            "Download Cluster Results CSV",
            data=csv_data,
            file_name="clustering_results.csv",
            mime="text/csv"
        )

        profile_csv = output["cluster_profile"].to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            "Download Cluster Profile CSV",
            data=profile_csv,
            file_name="cluster_profile.csv",
            mime="text/csv"
        )

        st.caption(
            "Note: Cluster 0, 1, 2 etc. are arbitrary labels. "
            "They do not represent a ranking or business category "
            "until you interpret the cluster profiles."
        )





elif menu == "📅 Forecasting Analysis":

    st.title("📅 Forecasting Analysis")

    st.write(
        "Forecast future business values using historical time-series data."
    )

    tables = st.session_state.get("tables", {})

    if not tables:
        single_df = st.session_state.get("cleaned_dataset")

        if single_df is None:
            single_df = st.session_state.get("dataset")

        if isinstance(single_df, pd.DataFrame):
            tables = {"Dataset": single_df}

    if not tables:
        st.warning("Please upload a dataset first.")
        st.stop()

    table_name = st.selectbox(
        "Select Dataset",
        list(tables.keys()),
        key="forecast_table"
    )

    df = tables[table_name]

    if not isinstance(df, pd.DataFrame) or df.empty:
        st.warning("Selected dataset is empty or invalid.")
        st.stop()

    st.subheader("1. Select Date and Target Columns")

    date_candidates = []

    for col in df.columns:
        if pd.api.types.is_datetime64_any_dtype(df[col]):
            date_candidates.append(col)
        elif (
            df[col].dtype == "object"
            or pd.api.types.is_string_dtype(df[col])
        ):
            parsed = pd.to_datetime(
                df[col].dropna().head(100),
                errors="coerce",
                format="mixed"
            )

            if len(parsed) > 0 and parsed.notna().mean() >= 0.70:
                date_candidates.append(col)

    numeric_candidates = [
        col for col in df.select_dtypes(include="number").columns
        if not pd.api.types.is_bool_dtype(df[col])
    ]

    if not date_candidates:
        st.warning(
            "No suitable date column found. "
            "Please upload data containing a date column."
        )
        st.stop()

    if not numeric_candidates:
        st.warning(
            "No numeric target column found."
        )
        st.stop()

    date_column = st.selectbox(
        "Date Column",
        date_candidates
    )

    target_column = st.selectbox(
        "Target Column to Forecast",
        numeric_candidates
    )

    st.divider()

    st.subheader("2. Forecast Configuration")

    frequency_options = {
        "Daily": "D",
        "Weekly": "W",
        "Monthly": "ME"
    }

    frequency_label = st.selectbox(
        "Forecast Frequency",
        list(frequency_options.keys()),
        index=2
    )

    frequency = frequency_options[frequency_label]

    aggregation = st.selectbox(
        "Aggregation Method",
        ["sum", "mean"],
        index=0,
        help=(
            "Sum is useful for revenue/orders. "
            "Mean is useful for average price, rating, etc."
        )
    )

    horizon = st.slider(
        "Future Periods to Forecast",
        min_value=1,
        max_value=24,
        value=3
    )

    st.caption(
        "For monthly forecasting, 3 periods means the next 3 months."
    )

    st.divider()

    if st.button("Run Forecasting", type="primary"):

        try:
            with st.spinner(
                "Preparing time series and training forecasting models..."
            ):

                output = run_forecasting(
                    df=df,
                    date_column=date_column,
                    target_column=target_column,
                    horizon=horizon,
                    frequency=frequency,
                    aggregation=aggregation
                )

            st.session_state["forecasting_result"] = output
            st.session_state["forecasting_table_name"] = table_name

            st.success("Forecasting completed successfully!")

        except Exception as e:
            st.error(f"Forecasting failed: {str(e)}")

    output = st.session_state.get("forecasting_result")

    if (
        output is not None
        and st.session_state.get("forecasting_table_name") == table_name
    ):

        st.divider()

        st.subheader("3. Forecast Summary")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Historical Periods",
            output["total_periods"]
        )

        col2.metric(
            "Forecast Periods",
            output["horizon"]
        )

        col3.metric(
            "Selected Model",
            output["best_model"]
        )

        st.caption(
            f"Target: {output['target_column']} | "
            f"Frequency: {output['frequency']} | "
            f"Aggregation: {output['aggregation']}"
        )

        st.divider()

        st.subheader("4. Model Comparison")

        st.dataframe(
            output["model_comparison"],
            use_container_width=True
        )

        st.write(
            "**MAE:** Mean Absolute Error. "
            "**RMSE:** Root Mean Squared Error. "
            "**MAPE:** Mean Absolute Percentage Error."
        )

        st.caption(
            "Lower MAE and RMSE generally indicate lower prediction error. "
            "MAPE may be unavailable when actual values are zero."
        )

        st.divider()

        st.subheader("5. Historical vs Future Forecast")

        historical = output["historical"].copy()

        historical_chart = historical.rename(
            columns={"Actual": "Value"}
        )

        historical_chart["Type"] = "Historical"

        future = output["forecast"].copy()

        future_chart = future.rename(
            columns={"Forecast": "Value"}
        )

        future_chart["Type"] = "Forecast"

        chart_data = pd.concat(
            [
                historical_chart[["Date", "Value", "Type"]],
                future_chart[["Date", "Value", "Type"]]
            ],
            ignore_index=True
        )

        fig = px.line(
            chart_data,
            x="Date",
            y="Value",
            color="Type",
            markers=True,
            title="Historical Data and Future Forecast"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.divider()

        st.subheader("6. Future Forecast Values")

        st.dataframe(
            output["forecast"],
            use_container_width=True
        )

        st.divider()

        st.subheader("7. Test Data: Actual vs Predicted")

        st.dataframe(
            output["test_predictions"],
            use_container_width=True
        )

        test_chart = output["test_predictions"].melt(
            id_vars=["Date"],
            value_vars=["Actual", "Predicted"],
            var_name="Type",
            value_name="Value"
        )

        test_fig = px.line(
            test_chart,
            x="Date",
            y="Value",
            color="Type",
            markers=True,
            title="Actual vs Predicted on Test Data"
        )

        st.plotly_chart(
            test_fig,
            use_container_width=True
        )

        st.divider()

        forecast_csv = output["forecast"].to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            "Download Future Forecast CSV",
            data=forecast_csv,
            file_name="future_forecast.csv",
            mime="text/csv"
        )

        comparison_csv = output["model_comparison"].to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            "Download Model Comparison CSV",
            data=comparison_csv,
            file_name="forecast_model_comparison.csv",
            mime="text/csv"
        )

        st.caption(
            "Forecasts are estimates based on historical patterns. "
            "Unexpected events, seasonality and business changes "
            "can affect actual future values."
        )



elif menu == "📊 Business Dashboard":

    tables = st.session_state.get("tables", {})

    if not tables:
        st.warning("Please upload a dataset first.")

    else:
        render_advanced_dashboard(
           tables,
           relationships=st.session_state.get(
              "confirmed_relationships", []
           )
        )
        



elif menu == "📄 Professional Reports":

    st.title("📄 Professional Reports")

    st.write(
        "Generate complete professional PDF and Excel reports "
        "for single datasets or multiple related tables."
    )

    # ----------------------------------
    # REPORT TYPE
    # ----------------------------------

    report_mode = st.radio(
        "Select Report Type",
        [
            "Single Dataset Report",
            "Multi-Table Report"
        ],
        horizontal=True,
        key="professional_report_mode"
    )

    report_tables = {}
    report_relationships = []

    # ----------------------------------
    # SINGLE DATASET REPORT
    # ----------------------------------

    if report_mode == "Single Dataset Report":

        report_df = st.session_state.get("cleaned_dataset")

        if report_df is None:
            report_df = st.session_state.get("dataset")

        if report_df is not None:

            single_table_name = (
                st.session_state.get("dataset_name")
                or "Dataset"
            )

            report_tables = {
                single_table_name: report_df
            }

        else:
            st.warning("Please upload a dataset first.")

    # ----------------------------------
    # MULTI-TABLE REPORT
    # ----------------------------------

    else:

        available_tables = st.session_state.get("tables", {})

        report_tables = {
            name: df
            for name, df in available_tables.items()
            if isinstance(df, pd.DataFrame)
        }

        report_relationships = st.session_state.get(
            "confirmed_relationships",
            []
        )

        if not report_tables:
            st.warning("Please upload multiple tables first.")

    # ----------------------------------
    # REPORT GENERATION
    # ----------------------------------

    if report_tables:

        st.divider()

        st.subheader("Available Datasets")

        for table_name, df in report_tables.items():

            st.write(
                f"**{table_name}** — "
                f"{df.shape[0]:,} rows × "
                f"{df.shape[1]:,} columns"
            )

        report_title = st.text_input(
            "Report Title",
            value="AI Excel Analyst - Data Analysis Report",
            key="professional_report_title"
        )

        st.divider()

        try:

            # Build complete report data
            report_data = build_report_data(
                report_tables,
                relationships=report_relationships
            )

            # ----------------------------------
            # EXECUTIVE SUMMARY
            # ----------------------------------

            st.subheader("1. Executive Summary")

            st.dataframe(
                report_data["summary"],
                use_container_width=True,
                hide_index=True
            )

            # ----------------------------------
            # TABLE-WISE REPORT PREVIEW
            # ----------------------------------

            selected_table = st.selectbox(
                "Select Table for Detailed Analysis",
                options=list(report_data["profiles"].keys()),
                key="professional_report_table"
            )

            selected_df = report_tables[selected_table]

            st.divider()

            st.subheader("2. Dataset Overview")

            col1, col2, col3, col4 = st.columns(4)

            col1.metric("Total Rows", f"{len(selected_df):,}")
            col2.metric("Total Columns", len(selected_df.columns))
            col3.metric(
                "Missing Values",
                int(selected_df.isna().sum().sum())
            )
            col4.metric(
                "Duplicate Rows",
                int(selected_df.duplicated().sum())
            )

            # ----------------------------------
            # DATA QUALITY
            # ----------------------------------

            st.divider()

            st.subheader("3. Data Quality & Column Profile")

            st.dataframe(
                report_data["profiles"][selected_table],
                use_container_width=True,
                hide_index=True
            )

            # ----------------------------------
            # NUMERIC ANALYSIS
            # ----------------------------------

            st.divider()

            st.subheader("4. Numeric Analysis")

            numeric_data = report_data.get(
                "numeric_analysis", {}
            ).get(selected_table)

            if numeric_data is not None and not numeric_data.empty:

                st.dataframe(
                    numeric_data,
                    use_container_width=True,
                    hide_index=True
                )

            else:
                st.info("No numeric analysis available.")

            # ----------------------------------
            # CATEGORICAL ANALYSIS
            # ----------------------------------

            st.divider()

            st.subheader("5. Categorical Analysis")

            categorical_data = report_data.get(
                "categorical_analysis", {}
            ).get(selected_table)

            if (
                categorical_data is not None
                and not categorical_data.empty
            ):

                st.dataframe(
                    categorical_data,
                    use_container_width=True,
                    hide_index=True
                )

            else:
                st.info("No categorical analysis available.")

            # ----------------------------------
            # RELATIONSHIPS
            # ----------------------------------

            if report_mode == "Multi-Table Report":

                st.divider()

                st.subheader("6. Confirmed Table Relationships")

                relationship_data = report_data.get(
                    "relationships"
                )

                if (
                    relationship_data is not None
                    and not relationship_data.empty
                ):

                    st.dataframe(
                        relationship_data,
                        use_container_width=True,
                        hide_index=True
                    )

                else:
                    st.info(
                        "No confirmed relationships available."
                    )

            # ----------------------------------
            # DATASET PREVIEW
            # ----------------------------------

            st.divider()

            st.subheader("7. Dataset Preview")

            st.dataframe(
                report_data["previews"][selected_table].head(10),
                use_container_width=True
            )

            # ----------------------------------
            # DOWNLOAD REPORTS
            # ----------------------------------

            st.divider()

            st.subheader("8. Download Professional Reports")

            col1, col2 = st.columns(2)

            with col1:

                excel_bytes = generate_excel_report(
                    report_tables,
                    report_title=report_title,
                    relationships=report_relationships
                )

                st.download_button(
                    label="📊 Download Excel Report",
                    data=excel_bytes,
                    file_name="AI_Excel_Analyst_Report.xlsx",
                    mime=(
                        "application/vnd.openxmlformats-officedocument."
                        "spreadsheetml.sheet"
                    ),
                    use_container_width=True
                )

            with col2:

                pdf_bytes = generate_pdf_report(
                    report_tables,
                    report_title=report_title,
                    relationships=report_relationships
                )

                st.download_button(
                    label="📄 Download PDF Report",
                    data=pdf_bytes,
                    file_name="AI_Excel_Analyst_Report.pdf",
                    mime="application/pdf",
                    use_container_width=True
                )

            # ----------------------------------
            # SAVE ANALYSIS TO HISTORY
            # ----------------------------------

            if report_mode == "Single Dataset Report":

                st.divider()

                st.subheader("9. Save Analysis to History")

                if st.button(
                    "Save Analysis to History",
                    key="save_professional_report_history"
                ):

                    try:

                        report_text = generate_ai_insights(
                            selected_df
                        )

                        success = save_analysis(
                            st.session_state.user["id"],
                            st.session_state.dataset_name,
                            selected_df,
                            report_text
                        )

                        if success:
                            st.success(
                                "Analysis saved successfully!"
                            )

                    except Exception as e:

                        st.error(
                            f"Unable to save analysis: {e}"
                        )

        except Exception as e:

            st.error("Professional report generation failed.")

            with st.expander("Technical Error Details"):

                st.exception(e)





elif menu == "🕘 Analysis History":

    st.title("🕘 Analysis History")

    st.write(
        "View your previously saved dataset analysis reports."
    )

    try:

        with st.spinner("Loading analysis history..."):

            history = get_user_history(
                st.session_state.user["id"]
            )

        if not history:

            st.info("No analysis history found.")

        else:

            st.subheader("Saved Analyses")

            # History overview
            st.metric(
                "Total Saved Analyses",
                len(history)
            )

            # History table
            history_df = pd.DataFrame(history)

            display_columns = [
                column for column in
                ["file_name", "created_at", "id"]
                if column in history_df.columns
            ]

            if display_columns:

                st.dataframe(
                    history_df[display_columns],
                    use_container_width=True,
                    hide_index=True
                )

            # Select saved report
            history_ids = {
                f"{item['file_name']} | {item['created_at']}":
                item["id"]
                for item in history
            }

            st.divider()

            st.subheader("View Saved Report")

            selected_history = st.selectbox(
                "Select an analysis",
                list(history_ids.keys())
            )

            if st.button("View Saved Report"):

                with st.spinner("Fetching saved report..."):

                    report = get_history_report(
                        st.session_state.user["id"],
                        history_ids[selected_history]
                    )

                if report and report.get("report_text"):

                    st.success("Report loaded successfully!")

                    st.markdown(report["report_text"])

                else:

                    st.info("No saved report available.")

    except Exception as e:

        st.error(
            f"Unable to load analysis history: {e}"
        )




elif menu == "⚙️ AI Provider Settings":

    st.title("⚙️ AI Provider Settings")

    st.write(
        "Choose which AI provider will power AI explanations."
    )

    # Read saved provider choice
    if "ai_provider" not in st.session_state:
        st.session_state.ai_provider = "ollama"

    provider_choice = st.selectbox(
        "Select AI Provider",
        ["ollama", "openai"],
        format_func=lambda value: (
            "Local Ollama (Free / Local)"
            if value == "ollama"
            else "OpenAI Cloud (API usage may be charged)"
        ),
        index=(
            0 if st.session_state.ai_provider == "ollama" else 1
        ),
        key="ai_provider_selector"
    )

    st.session_state.ai_provider = provider_choice

    st.divider()

    if provider_choice == "ollama":

        st.subheader("Local Ollama Configuration")

        ollama_model = st.text_input(
            "Ollama Model",
            value=st.session_state.get(
                "ollama_model",
                "llama3.2"
            )
        )

        ollama_url = st.text_input(
            "Ollama Base URL",
            value=st.session_state.get(
                "ollama_base_url",
                "http://localhost:11434"
            )
        )

        if st.button("Save Ollama Settings"):
            st.session_state.ollama_model = ollama_model.strip()
            st.session_state.ollama_base_url = ollama_url.strip()
            st.success("Ollama settings saved for this session.")

        if st.button("Check Ollama Connection"):

            status = get_provider_status(
                provider="ollama",
                model=ollama_model,
                base_url=ollama_url
            )

            if status["available"] and status.get("model_available"):
                st.success(status["message"])

            elif status["available"]:
                st.warning(status["message"])

            else:
                st.error(status["message"])

            if status.get("installed_models"):
                st.write("Installed models:")
                st.write(status["installed_models"])

    else:

        st.subheader("OpenAI Cloud Configuration")

        st.warning(
            "Cloud requests send the prompt and supplied result "
            "to OpenAI. Do not send sensitive or personal data "
            "without authorization. API usage may incur charges."
        )

        openai_model = st.text_input(
            "OpenAI Model",
            value=st.session_state.get(
                "openai_model",
                "gpt-4o-mini"
            )
        )

        # Read secret from Streamlit secrets or environment.
        import os

        try:
            secret_key = st.secrets.get(
                "OPENAI_API_KEY",
                ""
            )
        except Exception:
            secret_key = ""

        environment_key = os.getenv("OPENAI_API_KEY", "")

        configured_key = secret_key or environment_key

        if configured_key:
            st.success("OpenAI API key detected.")
        else:
            st.error(
                "OPENAI_API_KEY is not configured. "
                "Set it as an environment variable or in "
                ".streamlit/secrets.toml."
            )

        if st.button("Save OpenAI Settings"):
            st.session_state.openai_model = openai_model.strip()
            st.success("OpenAI model saved for this session.")

        if st.button("Check OpenAI Configuration"):

            status = get_provider_status(
                provider="openai",
                api_key=configured_key,
                model=openai_model
            )

            if status["available"]:
                st.success(status["message"])
            else:
                st.error(status["message"])

            st.caption(
                "This checks key configuration only. "
                "A real API request is needed to verify access "
                "and model permissions."
            )

    st.divider()

    st.subheader("Test AI Provider")

    test_prompt = st.text_area(
        "Enter a test prompt",
        value="Explain why data quality is important in business analytics.",
        height=100
    )

    if st.button("Send Test Prompt", type="primary"):

        try:

            if provider_choice == "ollama":

                result = generate_ai_response(
                    prompt=test_prompt,
                    provider="ollama",
                    model=st.session_state.get(
                        "ollama_model",
                        "llama3.2"
                    ),
                    base_url=st.session_state.get(
                        "ollama_base_url",
                        "http://localhost:11434"
                    )
                )

            else:

                try:
                    cloud_key = st.secrets.get(
                        "OPENAI_API_KEY",
                        ""
                    )
                except Exception:
                    cloud_key = ""

                cloud_key = (
                    cloud_key or os.getenv("OPENAI_API_KEY", "")
                )

                result = generate_ai_response(
                    prompt=test_prompt,
                    provider="openai",
                    api_key=cloud_key,
                    model=st.session_state.get(
                        "openai_model",
                        "gpt-4o-mini"
                    )
                )

            st.success(
                f"Response received from {result['provider']} "
                f"({result['model']})"
            )

            st.markdown(result["answer"])

        except (AIProviderError, ValueError) as error:
            st.error(str(error))

        except Exception as error:
            st.error("Unexpected AI provider error.")

            with st.expander("Technical details"):
                st.exception(error)


elif menu == "💾 My Saved Datasets":

    st.title("💾 My Saved Datasets")

    st.write(
        "Save your datasets securely and access them later."
    )

    # Save current table
    st.subheader("Save Current Table")

    if st.session_state.tables:

        table_names = list(st.session_state.tables.keys())

        selected_table = st.selectbox(
            "Select table to save",
            table_names,
            key="save_table_selector"
        )

        dataset_name = st.text_input(
            "Enter dataset name",
            key="save_dataset_name"
        )

        if st.button("Save Dataset", type="primary"):

            if not dataset_name.strip():
                st.warning("Please enter a dataset name.")

            else:
                try:
                    selected_df = st.session_state.tables[
                        selected_table
                    ]

                    save_user_dataset(
                        user_id=user_id,
                        dataset_name=dataset_name.strip(),
                        df=selected_df
                    )

                    st.success("Dataset saved successfully!")

                except Exception as e:
                    st.error(f"Unable to save dataset: {e}")

    else:
        st.info("Please upload a dataset first.")

    
    st.divider()
    st.subheader("Your Saved Datasets")

    try:
        saved_datasets = list_user_datasets(user_id)

        if saved_datasets:
            saved_df = pd.DataFrame(saved_datasets)
            st.dataframe(saved_df, use_container_width=True)

            dataset_names = [
                item["dataset_name"] for item in saved_datasets
            ]

            st.subheader("Load Saved Dataset")

            selected_saved_dataset = st.selectbox(
                "Select dataset to load",
                dataset_names,
                key="load_saved_dataset_selector"
            )

            if st.button("Load Dataset", type="primary"):
                try:
                    loaded_df = load_user_dataset(
                        user_id,
                        selected_saved_dataset
                    )

                    st.session_state.dataset = loaded_df.copy()
                    st.session_state.dataset_name = selected_saved_dataset
                    st.session_state.active_table_name = selected_saved_dataset
                    st.session_state.tables = {
                        selected_saved_dataset: loaded_df.copy()
                    }
                    st.session_state.raw_tables = {
                        selected_saved_dataset: loaded_df.copy()
                    }

                    st.session_state.cleaned_dataset = None
                    st.session_state.cleaning_summary = None

                    st.success(
                        f"{selected_saved_dataset} loaded successfully!"
                    )
                    st.rerun()

                except Exception as e:
                    st.error(f"Unable to load dataset: {e}")


            
        st.divider()
        st.subheader("Delete Saved Dataset")

        dataset_to_delete = st.selectbox(
            "Select dataset to delete",
            dataset_names,
            key="delete_saved_dataset_selector"
        )

        confirm_delete = st.checkbox(
            "I confirm that I want to permanently delete this dataset.",
            key="confirm_delete_saved_dataset"
        )

        if st.button("Delete Dataset", type="secondary"):
            if not confirm_delete:
                st.warning("Please confirm before deleting.")
            else:
                try:
                    delete_user_dataset(
                        user_id,
                        dataset_to_delete
                    )

                    st.success(
                        f"{dataset_to_delete} deleted successfully!"
                    )
                    st.rerun()

                except Exception as e:
                    st.error(f"Unable to delete dataset: {e}")



        else:
            st.info("You have no saved datasets yet.")

    except Exception as e:
        st.error(f"Unable to fetch saved datasets: {e}")
