# Technical Architecture

## 1. System Overview

AI Data Analyst Agent is a modular AI-powered analytical
system designed to transform raw datasets into interactive
dashboards, analytical insights, business recommendations,
and downloadable reports.

The architecture separates data processing, semantic
intelligence, AI orchestration, visualization, validation,
and reporting into independent components.

### Architecture Objectives

- Dataset-independent analytical processing
- Dynamic AI-driven dashboard planning
- Evidence-based business intelligence
- Structured AI response validation
- Modular and maintainable codebase
- Fault-tolerant cloud inference
- Free-tier-only cloud configuration
- Independent local AI inference

---

## 2. High-Level Architecture

```mermaid
flowchart TD
    A[Streamlit Application] --> B[Data Ingestion]
    B --> C[Data Profiling]
    C --> D[Data Cleaning]
    D --> E[Semantic Intelligence]
    E --> F[AI Orchestrator]
    F --> G[Dashboard Planning]
    G --> H[Blueprint Validation]
    H --> I[Dashboard Engine]
    I --> J[Interactive Visualizations]
    I --> K[Analytical Evidence]
    K --> L[Opportunity Analysis]
    K --> M[Financial Impact Analysis]
    L --> N[Insight Agent]
    M --> N
    N --> O[Insight Validation]
    O --> P[Report Generation]
    P --> Q[PDF Export]
    P --> R[JSON Export]
```

---

## 3. Architectural Layers

| Layer | Responsibility |
|---|---|
| Presentation | Streamlit interface and user interaction |
| Data Ingestion | CSV and Excel file loading |
| Data Processing | Profiling, cleaning and quality assessment |
| Semantic Intelligence | Context-aware column understanding |
| AI Orchestration | Agent coordination and LLM communication |
| Dashboard | KPI calculation and dynamic visualization |
| Validation | Structural and analytical verification |
| Reporting | Business insights and report generation |
| Infrastructure | Configuration, provider routing and monitoring |

---

## 4. Data Ingestion and Processing

### Components

- `src/etl/file_loader.py`
- `src/utils/datatype_detector.py`
- `src/utils/profiler.py`
- `src/cleaning/cleaner.py`
- `src/cleaning/decision_engine.py`
- `src/cleaning/recommendation_engine.py`

### Responsibilities

- Dataset ingestion
- Data type identification
- Missing value analysis
- Duplicate record identification
- Data quality assessment
- Cleaning recommendations
- Cleaning execution

The processing layer prepares datasets for subsequent
semantic and analytical operations.

---

## 5. Semantic Intelligence

### Components

- `src/intelligence/column_intelligence.py`
- `src/intelligence/dataset_profiler.py`
- `src/intelligence/embedding_engine.py`
- `src/intelligence/semantic_concepts.py`
- `src/intelligence/semantic_detector.py`

### Technologies

- Sentence Transformers
- PyTorch
- Semantic embeddings
- Cosine similarity

### Embedding Model

`all-MiniLM-L6-v2`

The semantic intelligence layer identifies the analytical
meaning of dataset attributes beyond their basic data types.

It helps distinguish measures, dimensions, identifiers,
temporal attributes, and business-related concepts.

### Processing Flow

```mermaid
flowchart LR
    A[Column Metadata] --> B[Semantic Embeddings]
    B --> C[Similarity Analysis]
    C --> D[Semantic Classification]
    D --> E[Analytical Opportunities]
    E --> F[AI Planning]
```

---

## 6. Multi-Agent AI Architecture

### AI Components

| Agent | Responsibility |
|---|---|
| AI Orchestrator | Coordinates analytical planning |
| Business Domain Agent | Understands business context |
| KPI Planner Agent | Supports relevant KPI planning |
| Dashboard Planning Agent | Generates dashboard blueprints |
| Insight Agent | Generates evidence-based business insights |

The agent components share a unified LLM interface
and structured response validation mechanisms.

### Base Agent Design

The base agent provides common functionality for:

- Prompt construction
- LLM communication
- Response parsing
- Pydantic schema validation

This design reduces duplicated implementation across
individual AI agents.

---

## 7. Multi-Provider LLM Infrastructure

### Supported Providers

| Provider | Mode | Role |
|---|---|---|
| Groq | Cloud | Primary provider |
| Gemini | Cloud | Secondary provider |
| OpenRouter | Cloud | Free-model fallback |
| Ollama | Local | Independent local inference |

### Default Cloud Routing

```mermaid
flowchart TD
    A[AI Agent] --> B[Unified LLM Client]
    B --> C[Fallback Manager]
    C --> D[Groq]
    D -->|Eligible Failure| E[Gemini]
    E -->|Eligible Failure| F[OpenRouter]

    D -->|Success| G[Response]
    E -->|Success| G
    F -->|Success| G

    F -->|No Available Model| H[Unavailable Error]

    B -->|Local Mode| I[Ollama]
    I --> G

    G --> J[Response Validation]
```

### Infrastructure Components

- `llm_client.py`
- `fallback_manager.py`
- `provider_errors.py`
- `provider_state.py`
- `provider_monitor.py`
- `usage_tracker.py`

### Reliability Mechanisms

- Provider-level fallback
- Model-level fallback
- Rate-limit handling
- Quota exhaustion handling
- Temporary provider cooldowns
- Temporary model cooldowns
- Retry-After support
- Automatic cooldown expiration
- Usage and response-time monitoring

---

## 8. Dynamic OpenRouter Model Routing

### Components

- `openrouter_client.py`
- `openrouter_model_registry.py`
- `openrouter_model_state.py`

The OpenRouter integration discovers eligible free models
and applies model availability and financial safety checks.

### Model Selection Pipeline

```mermaid
flowchart TD
    A[Model Discovery] --> B[Approved Model Filtering]
    B --> C[Pricing Verification]
    C --> D[Structured Output Compatibility]
    D --> E[Model Availability Check]
    E --> F[Model Selection]
    F --> G[Generation]
    G --> H[Reported Cost Validation]
    H --> I[Validated Response]

    G -->|Eligible Temporary Failure| J[Model Cooldown]
    J --> E

    H -->|Financial Safety Violation| K[Block Cloud Generation]
```

Account-level quota exhaustion is handled separately
from temporary model-level availability failures.

---

## 9. Financial Safety Architecture

The application is designed to operate using free-tier
cloud AI services without paid-model fallback.

### Application Configuration

```env
FREE_TIER_ONLY=true
ALLOW_PAID_MODELS=false
```

### Safety Mechanisms

1. Free-tier-only configuration enforcement
2. Approved OpenRouter free-model filtering
3. Pre-generation pricing verification
4. Zero-price routing restrictions
5. Post-generation reported cost verification
6. Unknown cost rejection
7. Nonzero cost rejection
8. Global cloud generation safety block

### Failure Behaviour

| Failure | System Behaviour |
|---|---|
| Provider rate limit | Apply cooldown and eligible fallback |
| Temporary model unavailability | Try another eligible free model |
| Account quota exhaustion | Stop attempts against that account |
| Missing provider configuration | Disable affected provider |
| Unknown OpenRouter cost | Block cloud generation |
| Nonzero OpenRouter cost | Block cloud generation |
| All providers unavailable | Return controlled error |

### Important Limitation

Application-level safety controls do not replace
provider-level billing restrictions.

Cloud providers must remain configured for free-tier usage.
Post-generation cost verification cannot reverse an
already incurred API charge.

Local Ollama inference remains independent of the
cloud provider routing system.

---

## 10. Autonomous Dashboard Engine

### Components

- `blueprint_generator.py`
- `blueprint_validator.py`
- `coverage_validator.py`
- `dashboard_blueprint.py`
- `dashboard_ai_engine.py`
- `dashboard_renderer.py`
- `chart_engine.py`
- `chart_models.py`
- `kpi_engine.py`
- `layout_engine.py`
- `relationship_engine.py`

### Dashboard Generation Process

1. Analyze dataset characteristics.
2. Identify analytical opportunities.
3. Generate an AI-driven dashboard blueprint.
4. Validate dataset column references.
5. Validate KPI and chart configurations.
6. Evaluate analytical coverage.
7. Calculate KPI values programmatically.
8. Prepare chart data.
9. Render interactive Plotly visualizations.

### Design Principle

AI determines the analytical plan, while deterministic
Python components execute numerical calculations and
visualization operations.

This separation improves numerical reliability and
reduces dependence on AI-generated calculations.

---

## 11. Analytical Evidence Engine

### Component

`src/reporting/evidence_builder.py`

The evidence engine prepares computed analytical
information for the AI insight generation process.

### Evidence Categories

- KPI results
- Descriptive statistics
- Distribution analysis
- Comparative analysis
- Temporal patterns
- Correlation analysis
- Anomaly detection
- Chart-level analytical evidence

Evidence identifiers support traceability between
generated findings and calculated analytical results.

---

## 12. Business Opportunity Analysis

### Components

- `src/reporting/opportunity_engine.py`
- `src/reporting/financial_impact_engine.py`

### Responsibilities

- Segment performance comparison
- Performance gap identification
- Contribution analysis
- Business opportunity identification
- Conditional financial impact estimation

Financial impact estimates represent analytical
scenarios rather than guaranteed business outcomes.

---

## 13. Insight Generation and Validation

### Components

- `src/ai/agents/insight_agent.py`
- `src/reporting/insight_models.py`
- `src/reporting/insight_validator.py`
- `src/reporting/report_generator.py`

### Report Structure

- Executive summary
- Key analytical findings
- Business recommendations
- Recommendation priorities
- Expected impact
- Analytical limitations
- Conclusion

### Validation Pipeline

```mermaid
flowchart LR
    A[Computed Evidence] --> B[Insight Agent]
    B --> C[Structured Response]
    C --> D[Pydantic Validation]
    D --> E[Evidence Reference Validation]
    E --> F[Analytical Report]
```

Invalid responses may be regenerated using
validation feedback within configured retry limits.

Evidence reference validation improves traceability,
but does not guarantee that every AI interpretation
is factually or causally correct.

---

## 14. Report Generation

### Components

- `src/reporting/report_generator.py`
- `src/reporting/report_renderer.py`
- `src/reporting/pdf_generator.py`

### Output Formats

- Interactive Streamlit report
- PDF analytical report
- Structured JSON report

The application and exported PDF use the same
validated analytical report object to maintain
consistency across presentation formats.

Report filenames are generated using the uploaded
dataset name.

---

## 15. Engineering Design Decisions

| Decision | Reason |
|---|---|
| Modular architecture | Maintainability and separation of concerns |
| Semantic embeddings | Context-aware dataset understanding |
| Agent-based components | Separation of analytical responsibilities |
| Unified LLM interface | Provider-independent AI communication |
| Pydantic validation | Structured AI responses |
| Deterministic calculations | Improved numerical reliability |
| Evidence-based reporting | Improved insight traceability |
| Multi-provider fallback | Improved cloud inference availability |
| Model cooldowns | Avoid repeated unavailable-model requests |
| Financial safety controls | Restrict unintended paid inference |
| Independent local inference | Alternative to cloud AI services |
| Streamlit | Rapid interactive application development |

---

## 16. Security and Privacy

- Environment-based API credential management
- Git exclusion of sensitive configuration files
- Git exclusion of private datasets and generated reports
- Repository credential scanning
- Free-tier financial safety enforcement

Cloud inference can transmit analytical context to
external AI providers.

Users should avoid uploading confidential, personal,
or commercially sensitive datasets without reviewing
the relevant provider data-handling policies.

---

## 17. Deployment Architecture

### Planned Public Deployment

```mermaid
flowchart TD
    A[User Browser] --> B[Streamlit Community Cloud]
    B --> C[Python Analytical Application]
    C --> D[Semantic Intelligence]
    C --> E[Cloud LLM Router]
    E --> F[Groq]
    E --> G[Gemini]
    E --> H[OpenRouter]
    C --> I[Dashboard and Report Generation]
    I --> A
```

### Local Deployment

```mermaid
flowchart LR
    A[Local Browser] --> B[Streamlit Application]
    B --> C[Analytical Pipeline]
    C --> D[Local Ollama Server]
    D --> C
    C --> E[Dashboard and Reports]
```

Public deployment remains subject to hosting resource
limits, model download requirements, and cloud provider
availability.

---

## 18. Testing Strategy

Local verification has covered:

- Data ingestion
- Data profiling
- Data cleaning
- Semantic intelligence
- Dashboard generation
- KPI calculation
- Blueprint validation
- Evidence generation
- Insight generation
- PDF generation
- Structured LLM responses
- Provider fallback
- Model fallback
- Cooldown management
- Error classification
- Financial safety
- Dependency verification
- Repository security

Public cloud deployment requires separate
environment-specific verification.

---

## 19. Known Limitations

- Free-tier API quotas
- Temporary cloud model unavailability
- Hosting memory and CPU constraints
- AI interpretation errors
- Large dataset processing requirements
- Dependence on external provider policies
- Local inference hardware requirements

---

## Author

Rushikesh Kolhe

Bachelor of Engineering in Artificial Intelligence
and Data Science