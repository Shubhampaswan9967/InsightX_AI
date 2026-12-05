# AI Excel Analyst – Smart Data Insight

An intelligent, interactive data analytics platform built with **Python and Streamlit** that transforms raw CSV and Excel datasets into meaningful business insights.

AI Excel Analyst combines data cleaning, exploratory data analysis, multi-table analysis, AI-powered question answering, automated business dashboards, machine learning capabilities, and downloadable reports in one application.

---

## Project Overview

AI Excel Analyst is designed to simplify the complete data analysis workflow. Users can upload single or multiple datasets, inspect data quality, clean and validate data, analyze business performance, explore relationships between tables, and generate actionable insights.

The platform also supports AI-powered dataset question answering, automated dashboard generation, forecasting, and report exports.

## Key Features

### 1. User Authentication & Security
- User registration and login
- Secure password hashing using Bcrypt
- Email OTP-based password reset
- User-specific analysis history
- Authentication and security utilities

### 2. Dataset Upload & Exploration
- CSV and Excel file uploads
- Multiple dataset upload
- Excel worksheet selection
- Dataset preview and profiling
- Data types and statistical summaries
- Numerical and categorical column detection

### 3. Advanced Data Cleaning
- Missing value detection and handling
- Duplicate record detection and removal
- Text cleaning and standardization
- Data type validation and conversion
- Outlier detection
- Before-and-after data comparison
- Cleaned dataset export

### 4. Data Quality & Validation
- Automated data quality audits
- Missing value analysis
- Duplicate detection
- Data validation checks
- Dataset profiling
- Data quality reporting

### 5. Exploratory Data Analysis (EDA)
- Numerical and categorical analysis
- Descriptive statistics
- Frequency and distribution analysis
- Correlation analysis
- Data visualization
- Automated analytical insights

### 6. Multi-Table Data Analysis
- Upload and analyze multiple datasets
- Detect relationships between tables
- Review and confirm table relationships
- Perform safe table joins
- Analyze combined datasets
- Multi-table business question answering
- Multi-table reporting

### 7. AI-Powered Business Question Answering
- Ask natural-language questions about datasets
- Generate answers using dataset information
- Interactive question-answering workflow
- Support for configurable AI providers
- Local AI integration using Ollama
- OpenAI integration where API credentials are configured

### 8. Universal Auto Business Dashboard
- Automatic business KPI detection
- Dynamic KPI cards
- Automatic business chart generation
- Revenue and profit analysis when available
- Category, product, city, and channel analysis when available
- Date-based trend analysis when date columns exist
- Interactive filters
- Filtered dataset preview
- CSV export of filtered data
- Interactive HTML dashboard export
- Professional PDF dashboard export

### 9. Advanced Analytics & Machine Learning
- Classification analysis
- Clustering analysis
- Regression analysis
- ML preprocessing utilities
- Forecasting capabilities

*Available analytical methods depend on the dataset, required columns, and supported inputs.*

### 10. Report Generation
- PDF reports
- Excel reports
- Business insights reports
- Dataset summaries
- Dashboard exports
- Multi-table reports

### 11. Analysis History
- Save previous analyses
- View saved analysis records
- Access user-specific analysis history
- Review previous reports

---

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | Interactive web application |
| Pandas | Data manipulation and analysis |
| NumPy | Numerical computing |
| Plotly | Interactive data visualization |
| MySQL | Database management |
| Scikit-learn | Machine learning |
| Ollama | Local AI model integration |
| OpenAI API | Cloud AI integration |
| ReportLab | PDF report generation |
| XlsxWriter | Excel report generation |
| Bcrypt | Secure password hashing |

---

## Project Structure

```text
AI_Excel_Analyst/
│
├── app.py
├── requirements.txt
├── .gitignore
│
├── modules/
│   ├── advanced_profiler.py
│   ├── ai_provider.py
│   ├── analysis_engine.py
│   ├── business_qa_engine.py
│   ├── business_questions.py
│   ├── classification_engine.py
│   ├── clustering_engine.py
│   ├── dashboard_engine.py
│   ├── data_quality_audit.py
│   ├── data_validation.py
│   ├── database_manager.py
│   ├── er_diagram.py
│   ├── forecasting_engine.py
│   ├── logger_config.py
│   ├── ml_preprocessing.py
│   ├── multi_table_analyzer.py
│   ├── multi_table_cleaner.py
│   ├── multi_table_context.py
│   ├── multi_table_dashboard.py
│   ├── multi_table_loader.py
│   ├── multi_table_qa.py
│   ├── multi_table_reports.py
│   ├── ollama_client.py
│   ├── regression_engine.py
│   ├── relationship_detector.py
│   ├── report_engine.py
│   ├── safe_relationship_engine.py
│   └── security_utils.py
│
├── tests/
│
├── database/
├── pages/
├── reports/
└── uploads/
```

*The structure above highlights the main application files and modules. Some folders may be created locally when the application runs.*

---

## Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Shubhampaswan9967/ai-excel-analyst.git
```

### 2. Navigate to the Project Folder

```bash
cd ai-excel-analyst
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure Environment Variables

Create a `.env` file in the project root and configure the credentials required by your application, such as:

- MySQL database connection details
- Email SMTP credentials for OTP functionality
- OpenAI API key, if using OpenAI

Never upload actual passwords, API keys, or email app passwords to GitHub.

### 6. Configure MySQL

Install and start MySQL Server. Create the required database and configure the connection settings expected by the application.

### 7. Configure Local AI (Optional)

Install Ollama and download a supported model if you want to use local AI processing.

Example:

```bash
ollama pull llama3.2
```

Ensure the Ollama service is running before using local AI features.

### 8. Run the Application

```bash
streamlit run app.py
```

The application will open in your browser.

---

## Testing

Run the project's unit tests using:

```bash
python -m unittest discover -s tests -v
```

---

## Project Objective

The objective of AI Excel Analyst is to bring multiple stages of the data analytics workflow into a single platform.

Instead of using separate tools for data cleaning, analysis, visualization, business question answering, and report generation, users can perform these tasks through one interactive application.

The project demonstrates practical implementation of Python, data analytics, SQL database integration, AI integration, dashboard development, and machine learning concepts.

---

## Future Improvements

- Cloud deployment and production configuration
- More advanced natural-language analytics
- Additional forecasting models
- Improved dashboard customization
- Advanced data connectors
- Performance optimization for large datasets

---

## Author

**Paswan Shubham Rambadan**

B.Tech – Computer Science and Engineering

- GitHub: [Shubhampaswan9967](https://github.com/Shubhampaswan9967)
- LinkedIn: [Paswan Shubham](https://www.linkedin.com/in/paswanshubham9967)

---

*Built with Python, Streamlit, and a passion for data analytics.*
