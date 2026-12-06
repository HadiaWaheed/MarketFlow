# MarketFlow 🚀

**An AI-powered Marketing Growth Platform**

MarketFlow is an ongoing software project focused on building an intelligent marketing platform that helps businesses plan, manage, and improve their marketing activities through AI-powered workflows and integrations.

The project is being developed with a modular backend architecture, RESTful APIs, and a PostgreSQL database.

> **Project Status:** Active Development  
> Currently, the backend foundation and Supabase database integration are implemented and tested.

---

## 🎯 Project Vision

The goal of MarketFlow is to build an intelligent marketing growth platform that can help businesses:

- Discover marketing opportunities.
- Plan and organize marketing campaigns.
- Generate marketing content with AI.
- Manage content across social media platforms.
- Analyze marketing performance.
- Automate repetitive marketing workflows with human approval.

These capabilities are part of the planned development roadmap and are not yet implemented.

---

## 🛠️ Technology Stack

### Backend

- **Python** – Core programming language
- **FastAPI** – Backend framework
- **REST API** – API architecture
- **SQLAlchemy** – Database ORM
- **Psycopg 3** – PostgreSQL database driver
- **Alembic** – Database migration management
- **Pydantic Settings** – Application configuration
- **Python-dotenv** – Environment variable management

### Database

- **Supabase PostgreSQL** – Managed relational database

### Testing

- **Pytest** – Automated testing
- **HTTPX** – API testing support

### Planned Technologies

- LangChain
- LangGraph
- LangSmith
- Model Context Protocol (MCP)
- External AI and social media APIs

---

## 📁 Project Structure

```text
MarketFlow/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── v1/
│   │   │       ├── endpoints/
│   │   │       └── router.py
│   │   │
│   │   ├── config/
│   │   │   └── settings.py
│   │   │
│   │   ├── core/
│   │   ├── db/
│   │   │   ├── base.py
│   │   │   └── session.py
│   │   │
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   ├── agents/
│   │   ├── integrations/
│   │   ├── utils/
│   │   └── main.py
│   │
│   └── tests/
│       ├── unit/
│       └── integration/
│
├── docs/
├── scripts/
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

---

## ⚙️ Getting Started

### 1. Clone the Repository

```bash
git clone https://github.com/AliSajid55/MarketFlow.git
cd MarketFlow
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root.

Add your Supabase PostgreSQL connection URL:

```env
DATABASE_URL="postgresql+psycopg://YOUR_DATABASE_CONNECTION_DETAILS"
```

Replace the placeholder with your actual Supabase connection details.

**Important:**
- Never commit your `.env` file.
- Never expose database passwords or secret keys.
- Keep `.env.example` free of real credentials.

### 5. Run the Backend

From the project root:

```bash
uvicorn app.main:app --app-dir backend --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

---

## 🔌 API Endpoints

The backend currently provides the following endpoints:

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | API root |
| GET | `/api/v1/health` | API health check |
| GET | `/api/v1/health/database` | Database connectivity check |

### Interactive API Documentation

FastAPI automatically provides interactive API documentation.

```text
http://127.0.0.1:8000/docs
```

Alternative documentation:

```text
http://127.0.0.1:8000/redoc
```

---

## 🗄️ Database Integration

MarketFlow uses **Supabase PostgreSQL** as its managed relational database.

The current database integration includes:

- SQLAlchemy engine configuration.
- Psycopg 3 PostgreSQL driver.
- Reusable database session factory.
- Environment-based database configuration.
- Database session dependency.
- Connection health monitoring using `SELECT 1`.
- Safe handling of missing or invalid database configuration.

The live Supabase database connection has been successfully verified.

Database models, relationships, and migrations are part of the upcoming development work.

---

## 🧪 Testing

Run the automated backend tests:

```bash
python -m pytest backend/tests -v
```

**Current test status:**

- 7 tests passed.
- API health endpoint tested.
- Database health endpoint tested.
- Missing and invalid database configuration tested.
- Database connection failure handling tested.
- Database session cleanup tested.

Unit tests use mocked database connections where appropriate; the live Supabase connection was separately verified.

---

## 🗺️ Development Roadmap

| Phase | Module | Status |
|---|---|---|
| 1 | FastAPI backend foundation | Completed |
| 2 | Supabase PostgreSQL integration | Completed |
| 3 | Database schema and ORM models | Planned |
| 4 | Alembic migrations | Planned |
| 5 | Authentication and authorization | Planned |
| 6 | Business and project management APIs | Planned |
| 7 | Marketing campaign management | Planned |
| 8 | AI agent architecture | Planned |
| 9 | LangChain and LangGraph workflows | Planned |
| 10 | MCP integrations | Planned |
| 11 | Social media integrations | Planned |
| 12 | Analytics and reporting | Planned |
| 13 | Comprehensive backend testing | Planned |
| 14 | Frontend development | Planned |

---

## 🔐 Security

Security is an important part of the development process.

Current practices include:

- Environment-based secret management.
- No hardcoded database credentials.
- `.env` excluded from Git.
- Safe database health-check responses.
- Database connection errors handled without exposing credentials.

Additional authentication, authorization, and security controls will be implemented in upcoming phases.

---

## 🤝 Contributing

Contributions, suggestions, and feedback are welcome.

As the project evolves, development documentation, architecture, and contribution guidelines will be expanded.

---

## 📌 Project Status

MarketFlow is currently under active development.

The initial FastAPI backend foundation is operational, and the Supabase PostgreSQL connection has been successfully established and tested.

More features and modules will be added incrementally.

---

**Built with Python, FastAPI, and Supabase PostgreSQL.**