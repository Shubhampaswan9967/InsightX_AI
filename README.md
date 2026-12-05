# InsightX AI 🚀
### AI-Powered Data Analytics & Business Intelligence Platform

**InsightX AI** is an intelligent, interactive data analytics platform built using **Python and Streamlit**. It transforms raw CSV and Excel datasets into meaningful business insights through automated data cleaning, exploratory data analysis, multi-table analytics, AI-powered question answering, interactive dashboards, machine learning utilities, and report generation.

**Upload. Analyze. Discover. Decide.**

---

## 📌 Project Overview

InsightX AI brings multiple stages of the data analytics workflow together in one platform.

Users can upload single or multiple datasets, explore data quality, clean and validate records, analyze business performance, discover relationships between tables, ask questions about their data, and generate interactive dashboards and reports.

The application also includes user authentication, analysis history, local AI integration, and advanced analytics capabilities.

---

## ✨ Key Features

### 1. 🔐 User Authentication & Security
- User registration and login
- Secure password hashing using Bcrypt
- Email OTP-based password reset
- User-specific analysis history
- Authentication and security utilities

### 2. 📂 Dataset Upload & Exploration
- CSV and Excel file uploads
- Multiple dataset upload
- Excel worksheet selection
- Dataset preview and profiling
- Column data types and statistical summaries
- Numerical and categorical column detection

### 3. 🧹 Advanced Data Cleaning
- Missing value detection and handling
- Duplicate record detection and removal
- Text cleaning and standardization
- Data type validation and conversion
- Outlier detection
- Before-and-after data comparison
- Cleaned dataset export

### 4. 🛡️ Data Quality & Validation
- Automated data quality audits
- Missing value analysis
- Duplicate detection
- Data validation checks
- Dataset profiling
- Data quality reporting

### 5. 📊 Exploratory Data Analysis (EDA)
- Numerical and categorical analysis
- Descriptive statistics
- Frequency and distribution analysis
- Correlation analysis
- Interactive data visualization
- Automated analytical insights

### 6. 🔗 Multi-Table Data Analysis
- Upload and analyze multiple datasets
- Automatic relationship detection
- Review and confirm table relationships
- Safe table joins
- Combined dataset analysis
- Multi-table business question answering
- Multi-table reporting

### 7. 🤖 AI-Powered Business Question Answering
- Ask natural-language questions about datasets
- Generate answers using available dataset information
- Interactive question-answering workflow
- Configurable AI provider support
- Local AI integration using Ollama
- OpenAI integration when API credentials are configured

### 8. 📈 Universal Auto Business Dashboard
- Automatic business KPI detection
- Dynamic KPI cards
- Automatic business chart generation
- Revenue and profit analysis when relevant columns exist
- Category, product, city, and channel analysis
- Date-based trend analysis when date columns exist
- Interactive dashboard filters
- Filtered dataset preview
- Filtered CSV export
- Interactive HTML dashboard export
- Professional PDF dashboard export

### 9. 🧠 Advanced Analytics & Machine Learning
- Classification analysis
- Clustering analysis
- Regression analysis
- Machine learning preprocessing utilities
- Forecasting capabilities

*Available analytical methods depend on dataset structure, required columns, and supported inputs.*

### 10. 📄 Report Generation
- PDF report generation
- Excel report generation
- Business insights reports
- Dataset summaries
- Dashboard exports
- Multi-table reports

### 11. 🗂️ Analysis History
- Save previous analyses
- View saved analysis records
- Access user-specific analysis history
- Review previous reports

---

## 🛠️ Technology Stack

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

## 📁 Project Structure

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

*This structure highlights the main application files and modules. Some folders may be created locally when the application runs.*

---

## ⚙️ Installation & Setup

### Prerequisites

- Python 3.10 or later
- MySQL Server
- Git
- Ollama (optional, for local AI functionality)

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

Activate on Windows:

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

**Security:** Never upload actual passwords, API keys, email app passwords, or other sensitive credentials to GitHub.

### 6. Configure MySQL

- Install and start MySQL Server.
- Create the required database.
- Configure the database connection settings expected by the application.

### 7. Configure Local AI (Optional)

Install Ollama and download a supported model.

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

## 🧪 Testing

Run the unit tests using:

```bash
python -m unittest discover -s tests -v
```

---

## 🎯 Project Objective

The objective of InsightX AI is to simplify and automate the data analytics workflow by combining data preparation, data quality assessment, exploratory data analysis, multi-table analytics, AI-powered insights, business intelligence dashboards, and machine learning utilities into one interactive platform.

The project demonstrates practical implementation of:

- Python programming
- Data analytics and data preprocessing
- SQL and database integration
- AI integration
- Business intelligence and dashboard development
- Machine learning concepts
- Interactive application development

---

## 🔮 Future Improvements

- Cloud deployment and production configuration
- More advanced natural-language analytics
- Additional forecasting models
- Improved dashboard customization
- Advanced data connectors
- Performance optimization for large datasets

---

## 👨‍💻 Author

**Paswan Shubham Rambadan**

B.Tech – Computer Science and Engineering

- **GitHub:** [Shubhampaswan9967](https://github.com/Shubhampaswan9967)
- **LinkedIn:** [Paswan Shubham](https://www.linkedin.com/in/paswanshubham9967)

---

### Built with Python, Streamlit, and a passion for Data Analytics.

⭐ If you find this project interesting, consider giving it a star on GitHub!
