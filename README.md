# AI Data Analyst Agent

[![Live Demo](https://img.shields.io/badge/Live%20Demo-Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://ai-data-analysis-agent-rushi.streamlit.app/)

## Live Application

The AI Data Analyst Agent is deployed on Streamlit Community Cloud
and is publicly accessible.

**[Launch AI Data Analyst Agent](https://ai-data-analysis-agent-rushi.streamlit.app/)**

No installation, registration or personal API key is required.

### Try the Application

1. Upload a CSV or Excel dataset.
2. Review the dataset profile and data quality report.
3. Apply intelligent data cleaning recommendations.
4. Generate an AI-powered interactive dashboard.
5. Explore analytical findings and business recommendations.
6. Download the analytical PDF report.

> **Note:** The application operates using free-tier AI providers.
> Response times and availability may vary depending on API quotas
> and cloud resource limits. Avoid uploading confidential or
> sensitive datasets.

### Transform Raw Data into Actionable Business Intelligence with AI

An AI-powered data analytics platform that transforms raw datasets into interactive dashboards, evidence-based business insights, actionable recommendations, and downloadable analytical reports.

The system combines semantic intelligence, multi-agent AI architecture, automated data processing, dynamic visualization, and multi-provider LLM orchestration to automate major stages of the data analytics workflow.

---

## Project Overview

Traditional data analytics requires significant manual effort in understanding datasets, cleaning data, selecting KPIs, designing dashboards, identifying trends, and preparing business reports.

AI Data Analyst Agent automates these processes through an intelligent analytical pipeline that adapts to the structure, characteristics, and business context of uploaded datasets.

Unlike conventional dashboards with predefined metrics and visualizations, this application dynamically plans analytical dashboards based on the available data.

---

## Key Features

### Intelligent Data Processing

- CSV and Excel dataset ingestion
- Automated dataset profiling
- Data type detection
- Missing value identification
- Duplicate record detection
- Intelligent data cleaning recommendations
- Automated data cleaning
- Data quality assessment

### Semantic Intelligence

- Semantic column understanding
- Sentence Transformer-based embeddings
- Context-aware column classification
- Business domain identification
- Numerical and categorical attribute detection
- Temporal attribute identification
- Analytical opportunity discovery

### Autonomous Dashboard Generation

- AI-driven dashboard planning
- Dynamic KPI selection
- Context-aware chart recommendations
- Interactive Plotly visualizations
- Automated dashboard layout
- Dynamic dataset filters
- Relationship analysis
- Dashboard blueprint validation
- Analytical coverage validation

### AI-Powered Business Intelligence

- Evidence-based analytical findings
- Statistical analysis
- Trend and pattern identification
- Anomaly detection
- Correlation analysis
- Business opportunity identification
- Financial impact estimation
- Actionable business recommendations
- Analytical limitations and risk identification

### Automated Report Generation

- AI-generated executive summaries
- Structured business insights
- Prioritized recommendations
- Evidence-linked analytical findings
- Professional PDF reports
- JSON report export
- Dataset-based report naming
- Consistent insights across the application and exported reports

### Multi-Provider AI Architecture

- Groq cloud inference
- Google Gemini cloud inference
- OpenRouter cloud inference
- Ollama local inference
- Automatic cloud provider fallback
- Dynamic OpenRouter free-model discovery
- Model-level fallback
- Provider and model cooldown management
- Rate-limit and quota handling
- Centralized API usage tracking
- Response time and token monitoring

### Financial Safety

- Free-tier-only application configuration
- Approved OpenRouter free-model registry
- Pre-generation pricing verification
- Post-generation reported cost validation
- Paid model restrictions
- Automatic rejection of unknown or nonzero OpenRouter costs
- Global cloud generation safety block
- Independent local inference through Ollama

---

## Application Demonstration

### Application Interface

Upload a dataset and begin the intelligent analytical workflow.

![Application Interface](assets/screenshots/01_homepage.png)

### Dataset Understanding

Automatically profile datasets and identify data quality issues.

![Dataset Overview](assets/screenshots/02_dataset_overview%201.png)

### Intelligent Data Cleaning

Review context-aware cleaning recommendations and prepare datasets for analysis.

![Data Cleaning](assets/screenshots/03_data_cleaning%201.png)

### AI-Generated Dashboard

Generate dynamic KPIs, visualizations, and interactive analytical dashboards based on dataset characteristics.

![AI Dashboard](assets/screenshots/04_ai_dashboard.png)

### Interactive Visualizations

Explore meaningful patterns, trends, comparisons, and relationships.

![Dashboard Visualizations](assets/screenshots/05_dashboard_charts%201.png)

### AI-Powered Business Insights

Generate structured analytical findings grounded in programmatically calculated evidence.

![Business Insights](assets/screenshots/06_business_insights%201.png)

### Actionable Business Recommendations

Identify business opportunities and receive prioritized analytical recommendations.

![Business Recommendations](assets/screenshots/07_recommendations.png)

### Additional Application Screenshots

Explore the complete application workflow, including detailed dataset profiling, analytical limitations, report generation, and additional visualizations.

[View All Application Screenshots](assets/screenshots/)

---

## Sample Analytical Report

The application generates downloadable analytical reports containing:

- Executive summary
- Key analytical findings
- Business performance insights
- Business opportunities
- Prioritized recommendations
- Financial impact estimates where applicable
- Analytical limitations
- Conclusion

[View Sample Analytical Report (PDF)](assets/reports/sample_analytical_report.pdf)

---

## Technical Documentation

For a detailed explanation of the system architecture, AI agents, analytical pipeline, provider fallback mechanisms, validation strategies, and financial safety controls, refer to the technical documentation.

- [Technical Architecture](docs/ARCHITECTURE.md)
- [Project Changelog](CHANGELOG.md)

---

## System Architecture

```mermaid
flowchart TD

    A[Dataset Upload] --> B[Data Ingestion]
    B --> C[Dataset Profiling]
    C --> D[Data Quality Assessment]
    D --> E[Intelligent Data Cleaning]
    E --> F[Semantic Intelligence]

    F --> G[AI Orchestration]
    G --> H[Business Domain Understanding]
    G --> I[KPI and Dashboard Planning]

    H --> I
    I --> J[Dashboard Blueprint Validation]
    J --> K[Interactive Dashboard]

    K --> L[Analytical Evidence Builder]
    L --> M[Business Opportunity Analysis]
    L --> N[Financial Impact Analysis]

    M --> O[AI Insight Generation]
    N --> O
    O --> P[Insight Validation]

    P --> Q[Business Intelligence Report]
    Q --> R[PDF Export]
    Q --> S[JSON Export]
```

---

## Multi-Provider LLM Architecture

The application uses a unified LLM interface to manage multiple AI providers while maintaining structured responses, fallback capabilities, and financial safety controls.

```mermaid
flowchart TD

    A[AI Agents] --> B[Unified LLM Client]
    B --> C{Inference Mode}

    C -->|Cloud| D[Provider Fallback Manager]
    C -->|Local| E[Ollama]

    D --> F[Groq]
    F -->|Eligible Failure| G[Gemini]
    G -->|Eligible Failure| H[OpenRouter]

    H --> I[Approved Free Model Registry]
    I --> J[Model-Level Routing]
    J --> K[Eligible Free Models]

    F -->|Success| L[Structured Response]
    G -->|Success| L
    K -->|Success| L
    E --> L

    L --> M[Pydantic Validation]
    M --> N[Analytical Pipeline]
```

### Provider Configuration

| Provider | Role | Inference |
|----------|------|-----------|
| Groq | Primary cloud provider | Cloud |
| Gemini | Secondary cloud provider | Cloud |
| OpenRouter | Dynamic free-model fallback | Cloud |
| Ollama | Independent local provider | Local |

### Reliability Mechanisms

- Automatic provider switching for eligible failures
- Dynamic discovery of approved free models
- Temporary model and provider cooldowns
- Account-level quota exhaustion handling
- Structured response validation
- Centralized usage monitoring
- Financial safety exception handling

The system stops cloud generation when a financial safety violation is detected instead of switching to a paid model.

---

## Technology Stack

| Category | Technologies |
|----------|-------------|
| Programming Language | Python |
| Application Framework | Streamlit |
| Data Processing | Pandas, NumPy, OpenPyXL |
| Data Visualization | Plotly |
| Semantic Intelligence | Sentence Transformers |
| Deep Learning | PyTorch, Transformers |
| Machine Learning | Scikit-learn |
| Cloud AI | Groq, Gemini, OpenRouter |
| Local AI | Ollama |
| Structured Validation | Pydantic |
| API Communication | Requests, HTTPX |
| Report Generation | ReportLab |
| Configuration Management | Python-dotenv |
| Version Control | Git, GitHub |

---

## Project Structure

```text
AI-Data-Analyst-Agent/
│
├── app.py
├── requirements.txt
├── README.md
├── CHANGELOG.md
├── .env.example
├── .gitignore
│
├── .streamlit/
│   └── config.toml
│
├── assets/
├── docs/
├── data/
├── tests/
│
└── src/
    │
    ├── ai/
    │   ├── agents/
    │   ├── config.py
    │   ├── llm_client.py
    │   ├── fallback_manager.py
    │   ├── groq_client.py
    │   ├── gemini_client.py
    │   ├── openrouter_client.py
    │   ├── openrouter_model_registry.py
    │   ├── openrouter_model_state.py
    │   ├── ollama_client.py
    │   ├── provider_errors.py
    │   ├── provider_state.py
    │   ├── provider_monitor.py
    │   ├── usage_tracker.py
    │   └── validation_pipeline.py
    │
    ├── cleaning/
    ├── dashboard/
    ├── intelligence/
    ├── reporting/
    ├── etl/
    ├── ui/
    ├── utils/
    ├── database/
    ├── config/
    ├── validation/
    └── visualization/
```

---

## Installation and Setup

### Prerequisites

- Python 3.13
- Git
- Internet connection for cloud inference
- At least one configured cloud AI provider, or Ollama for local inference

### 1. Clone the Repository

```bash
git clone https://github.com/rushikesh-k24/AI-Data-Analyst-Agent.git
cd AI-Data-Analyst-Agent
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate on macOS or Linux:

```bash
source .venv/bin/activate
```

Activate on Windows:

```bash
.venv\Scripts\activate
```

### 3. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file using the provided `.env.example` template.

For macOS or Linux:

```bash
cp .env.example .env
```

For Windows Command Prompt:

```bash
copy .env.example .env
```

Configure the API credentials for your selected cloud providers.

```env
LLM_PROVIDER=groq

LLM_FALLBACK_ENABLED=true
LLM_FALLBACK_ORDER=groq,gemini,openrouter

FREE_TIER_ONLY=true
ALLOW_PAID_MODELS=false

GROQ_API_KEY=
GEMINI_API_KEY=
OPENROUTER_API_KEY=
```

Never commit actual API credentials to the repository.

Use provider accounts configured for free-tier usage without automatic paid upgrades.

### 5. Run the Application

```bash
streamlit run app.py
```

The application will open in your browser.

---

## Local AI Mode

The application also supports local LLM inference through Ollama.

Install Ollama and download the supported local model:

```bash
ollama pull qwen2.5:7b
```

Update your local `.env` configuration:

```env
LLM_PROVIDER=ollama
LLM_FALLBACK_ENABLED=false

OLLAMA_MODEL=qwen2.5:7b
OLLAMA_HOST=http://localhost:11434
```

Ensure Ollama is running before launching the application.

Local inference avoids cloud LLM API charges and does not require cloud provider API keys.

---

## Application Workflow

1. Upload a CSV or Excel dataset.
2. Inspect dataset characteristics and data quality.
3. Review intelligent cleaning recommendations.
4. Apply data cleaning operations.
5. Generate an AI-powered analytical dashboard.
6. Explore interactive visualizations and KPIs.
7. Generate evidence-based business insights.
8. Review business opportunities and recommendations.
9. Download the analytical report in PDF or JSON format.

---

## Engineering Highlights

### Dynamic Analytical Planning

The AI system selects KPIs and visualizations based on dataset characteristics instead of relying on a predefined dashboard template.

### Semantic Column Understanding

Embedding-based semantic intelligence helps identify the meaning and analytical relevance of dataset columns beyond their basic data types.

### Evidence-Based AI Insights

Statistical evidence is calculated programmatically and provided to the AI insight generation pipeline.

This approach reduces dependence on unsupported numerical claims and improves analytical consistency.

### Structured AI Validation

Pydantic schemas and analytical validators help ensure that AI-generated responses conform to expected structures and reference valid dataset attributes.

### Fault-Tolerant AI Orchestration

The application handles eligible provider failures, rate limits, temporary model unavailability, and quota exhaustion through multi-level fallback mechanisms.

### Financial Safety by Design

The cloud inference architecture is designed around free-tier usage, approved models, pricing checks, and financial safety restrictions.

---

## Testing and Validation

The application has undergone local testing across the following components:

- Dataset ingestion and profiling
- Data cleaning pipeline
- Semantic column intelligence
- Dashboard generation
- Dashboard blueprint validation
- KPI calculation
- Interactive chart generation
- Analytical evidence generation
- Business insight generation
- PDF report generation
- Structured LLM responses
- Cloud provider fallback
- Dynamic free-model selection
- Model cooldown management
- Rate-limit and quota handling
- Financial safety validation
- Environment configuration
- Repository credential scanning

---

## Use Cases

- Sales and revenue analysis
- Retail performance analysis
- Customer behavior analysis
- Financial data exploration
- Real estate data analysis
- Operational performance monitoring
- Exploratory data analysis
- Business intelligence reporting

---

## Limitations

- Cloud AI availability depends on provider quotas and free-tier capacity.
- Free models and provider policies may change over time.
- Large datasets may require additional processing resources.
- AI-generated interpretations should be reviewed before business decisions.
- Financial impact estimates represent analytical scenarios rather than guaranteed outcomes.
- Cloud inference may transmit analytical context to external AI providers.
- Application-level financial safety controls do not replace provider-level billing restrictions.
- Local inference performance depends on available hardware.

---

## Future Enhancements

- Natural language data querying
- Conversational analytics assistant
- Database connectivity
- Automated recurring analytical reports
- Advanced forecasting
- Multi-dataset relationship analysis
- Additional business intelligence integrations

---

## Author

### Rushikesh Kolhe

Bachelor of Engineering in Artificial Intelligence and Data Science

Interests:

- Artificial Intelligence
- Machine Learning
- Data Analytics
- AI Agents
- AI Automation
- Business Intelligence

GitHub: [rushikesh-k24](https://github.com/rushikesh-k24)

---

## Project Status

Core application development and local testing completed.

Public cloud deployment is in progress.

---

**Built to transform raw data into meaningful, actionable business intelligence using Artificial Intelligence.**