# 🤖 Autonomous Data Analytics Agent

> **Enterprise-grade AI Data Analyst that enables non-technical users to explore data through natural language conversation.**

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109+-green.svg)](https://fastapi.tiangolo.com)
[![Next.js](https://img.shields.io/badge/Next.js-14+-black.svg)](https://nextjs.org)
[![LangGraph](https://img.shields.io/badge/LangGraph-latest-purple.svg)](https://langchain-ai.github.io/langgraph/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## 🎯 What It Does

Transform how your organization interacts with data. Business users can:

- 📤 **Upload datasets** (CSV, Excel, Parquet)
- 🔌 **Connect databases** (PostgreSQL, MySQL, SQL Server, Snowflake)
- 💬 **Ask questions in plain English**
- 📊 **Get interactive visualizations**
- 🧠 **Receive AI-generated insights**
- 🔍 **Follow up conversationally**

### Example Conversation

```
User: "Show me monthly revenue trends"
AI: [Generates SQL → Executes → Creates chart → Explains insights]

User: "Which customers are churning?"
AI: [Runs Python analysis → Identifies patterns → Suggests actions]

User: "What explains the Q3 expense spike?"
AI: [Deep-dive analysis → Root cause → Correlation matrix → Recommendations]
```

## 🏗️ Architecture

Built as a **multi-agent system** using LangGraph with 8 specialized agents:

| Agent | Role |
|-------|------|
| **Coordinator** | Routes queries and manages state |
| **Schema Discovery** | Understands data structure |
| **Planning** | Creates execution strategy |
| **SQL Agent** | Generates safe SQL queries |
| **Python Agent** | Statistical & ML analysis |
| **Visualization** | Creates interactive charts |
| **Insight Generation** | Extracts business insights |
| **Response** | Formats final output |

## 🚀 Quick Start

### Prerequisites

- Docker & Docker Compose
- OpenAI/Anthropic API key
- 8GB RAM minimum

### One-Command Startup

```bash
# Clone and start
git clone https://github.com/your-org/data-analytics-agent.git
cd data-analytics-agent
cp .env.example .env
# Edit .env with your API keys
docker-compose up --build
```

Access the application at `http://localhost:3000`

### Manual Setup

```bash
# Backend
cd backend
pip install -r requirements.txt
uvicorn src.main:app --reload

# Frontend
cd frontend
npm install
npm run dev

# Agents
cd agents
pip install -r requirements.txt
python -m src.main
```

## 📁 Project Structure

```
data-analytics-agent/
├── frontend/          # Next.js 14 + TypeScript + Tailwind + shadcn/ui
├── backend/           # FastAPI + Python + JWT + Streaming
├── agents/            # LangGraph multi-agent orchestration
├── tools/             # Data connectors, executors, visualizers
├── database/          # PostgreSQL schemas and migrations
├── docker/            # Container configs
├── docs/              # Documentation and diagrams
└── tests/             # Unit, integration, and E2E tests
```

## 🔧 Core Features

### Data Sources
- ✅ CSV, Excel, Parquet uploads
- ✅ PostgreSQL, MySQL, SQL Server, Snowflake connections
- ✅ DuckDB for local analytics
- ✅ Automatic schema inference

### AI Capabilities
- ✅ Natural language to SQL/Python
- ✅ Automatic chart selection (Plotly)
- ✅ Statistical analysis & ML
- ✅ Conversational memory & follow-ups
- ✅ Error recovery & query refinement
- ✅ Multi-LLM support (Claude, GPT-4, Gemini, Ollama)

### Enterprise Features
- ✅ Role-based access control
- ✅ JWT authentication
- ✅ Sandboxed code execution
- ✅ SQL injection prevention
- ✅ Audit logging
- ✅ Export (PDF, PNG, CSV)

## 📊 Supported Visualizations

- Bar & Line charts
- Scatter plots
- Histograms
- Heatmaps
- Pie charts
- Box plots
- Correlation matrices
- Custom Plotly configurations

## 🔐 Security

- JWT-based authentication with refresh tokens
- Role-based access control (Admin, Analyst, Viewer)
- Sandboxed Python execution with resource limits
- SQL query validation and injection prevention
- Encrypted secrets management
- Prompt injection protection

## 📈 Observability

- Structured JSON logging
- LLM call tracking (tokens, latency, cost)
- Execution metrics
- Error tracking
- OpenTelemetry tracing

## 🧪 Testing

```bash
# Run all tests
docker-compose -f docker-compose.test.yml up

# Unit tests
pytest tests/unit/

# Integration tests
pytest tests/integration/

# E2E tests
playwright test tests/e2e/
```

## 📚 Documentation

- [Architecture](docs/ARCHITECTURE.md) - System design and data flow
- [API Documentation](docs/API.md) - REST API reference
- [Deployment Guide](docs/DEPLOYMENT.md) - Production deployment
- [Contributing](CONTRIBUTING.md) - Development guidelines

## 🛠️ Tech Stack

**Frontend**
- Next.js 14 (App Router)
- TypeScript
- Tailwind CSS
- shadcn/ui
- Plotly.js
- React Query

**Backend**
- FastAPI
- Python 3.11+
- SQLAlchemy
- Celery + Redis
- PostgreSQL

**AI/ML**
- LangGraph
- LangChain
- Pandas / Polars / DuckDB
- Plotly
- Multiple LLM providers

**Infrastructure**
- Docker + Docker Compose
- GitHub Actions
- Prometheus + Grafana
- Redis (caching + queues)

## 📄 License

MIT License - see [LICENSE](LICENSE) for details.

## 🤝 Contributing

We welcome contributions! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## 📞 Support

- Issues: [GitHub Issues](https://github.com/your-org/data-analytics-agent/issues)
- Discussions: [GitHub Discussions](https://github.com/your-org/data-analytics-agent/discussions)
- Email: support@your-org.com

---

Built with ❤️ by the Applied AI Engineering team.
