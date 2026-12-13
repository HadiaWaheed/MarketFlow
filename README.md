# MarketFlow 🚀

**An AI-Powered Marketing Growth Platform**

MarketFlow is an ongoing software project focused on building an intelligent marketing growth platform that helps businesses discover opportunities, plan campaigns, manage content, and improve marketing performance through AI-powered workflows and integrations.

The platform is being developed with a modular backend architecture, RESTful APIs, and a managed PostgreSQL database.

> **Project Status:** Active Development  
> **Current Milestone:** Backend Foundation, Database Integration, ORM Models, Migrations, Security Utilities, and Authentication APIs.

---

## 🎯 Project Vision

The goal of MarketFlow is to build an intelligent marketing growth platform that helps businesses:

- Discover marketing opportunities.
- Plan and organize marketing campaigns.
- Generate marketing content using AI.
- Manage content across social media platforms.
- Analyze marketing performance.
- Automate repetitive marketing workflows.
- Use AI agents with human approval before important actions.

These capabilities are part of the long-term vision and will be implemented progressively.

---

## 🛠️ Technology Stack

### Backend

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| FastAPI | Backend framework for building REST APIs |
| SQLAlchemy | Database ORM |
| Alembic | Database schema migrations |
| Pydantic Settings | Application configuration |
| Python-dotenv | Environment variable management |
| Psycopg 3 | PostgreSQL database driver |
| PyJWT | JWT creation and verification |
| Argon2 | Secure password hashing |

### Database

- **Supabase PostgreSQL** – Managed relational database.

### Testing

| Technology | Purpose |
|---|---|
| Pytest | Automated testing |
| HTTPX | API testing support |
| FastAPI TestClient | Endpoint testing |

### Planned AI Technologies

- LangChain
- LangGraph
- LangSmith
- Model Context Protocol (MCP)
- Large Language Models (LLMs)
- External AI and social media APIs
- Retrieval-Augmented Generation (RAG)

---

## 📁 Project Structure

```text
MarketFlow/
│
├── backend/
│   ├── alembic/
│   │   └── versions/
│   │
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
│   │   │   └── security.py
│   │   │
│   │   ├── db/
│   │   │   ├── base.py
│   │   │   └── session.py
│   │   │
│   │   ├── models/
│   │   │   └── user.py
│   │   │
│   │   └── main.py
│   │
│   ├── tests/
│   │   ├── unit/
│   │   └── test_security.py
│   │
│   └── alembic.ini
│
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

*Note: This represents the main project structure. Additional modules and files will be added as development progresses.*

---

## ⚙️ Getting Started

### 1. Clone the Repository

```bash
git clone https://github.com/HadiaWaheed/MarketFlow.git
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

Use `.env.example` as a reference and configure the required environment variables.

Example:

```env
DATABASE_URL="YOUR_SUPABASE_POSTGRESQL_CONNECTION_URL"
JWT_SECRET_KEY="YOUR_GENERATED_SECRET"
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=30
```

Generate a secure JWT secret using:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

**Important:**

- Never commit your `.env` file.
- Never expose database passwords or JWT secrets.
- Keep `.env.example` free of real credentials.
- Use your own Supabase connection details.

---

## 🚀 Running the Backend

From the project root:

```powershell
uvicorn app.main:app --app-dir backend --reload
```

The backend will run at:

```text
http://127.0.0.1:8000
```

### Interactive API Documentation

FastAPI automatically generates interactive API documentation.

- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

---

## 🔌 Current REST API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | API root |
| GET | `/api/v1/health` | API health check |
| GET | `/api/v1/health/database` | Database connectivity check |
| POST | `/api/v1/auth/register` | Register a new user account |
| POST | `/api/v1/auth/login` | Authenticate a user and return a JWT bearer access token |
| GET | `/api/v1/auth/me` | Return the current authenticated user; requires a bearer token |

User registration, login, and current-user retrieval are implemented. Authorization and session-management endpoints remain planned.

---

## 🗄️ Database Architecture

MarketFlow uses **Supabase PostgreSQL** as its managed relational database.

The implemented database foundation includes:

- SQLAlchemy engine configuration.
- Psycopg 3 PostgreSQL driver.
- Reusable database session factory.
- Environment-based database configuration.
- Database session dependency.
- Database health monitoring using `SELECT 1`.
- Safe handling of missing or invalid database configuration.
- SQLAlchemy declarative base.
- User ORM model.
- Alembic migration configuration.

### Current Database Models

| Model | Description | Status |
|---|---|---|
| User | Application user account | Implemented |

### Database Migrations

Alembic is used to manage database schema changes.

Check the current migration:

```powershell
python -m alembic -c backend/alembic.ini current
```

Apply migrations:

```powershell
python -m alembic -c backend/alembic.ini upgrade head
```

The initial users table migration has been successfully applied to Supabase PostgreSQL.

---

## 🔐 Security Foundation

Security is an important part of MarketFlow's backend architecture.

### Implemented Security Features

- Argon2 password hashing for registration and password verification for login.
- JWT access-token creation and HS256 signature verification.
- User registration and login APIs.
- Current-user authentication through an `Authorization: Bearer` token.
- Reusable bearer-token validation for protected endpoints.
- Required JWT claim validation.
- JWT secret configuration validation.
- Minimum JWT secret length checks.
- Rejection of weak and placeholder JWT secrets.
- Environment-based secret management.
- Inactive and deleted user rejection.
- Database error sanitization.
- Safe database health-check responses.

Authentication is backed by the Supabase PostgreSQL user model. Protected endpoints validate bearer tokens before loading the current user.

**Note:** Refresh tokens, logout, OAuth providers, and frontend authentication features are not implemented.

---

## 🧪 Testing

MarketFlow uses Pytest for automated backend testing.

Run the complete test suite:

```powershell
python -m pytest backend/tests -v
```

### Latest Verified Test Results

| Test Category | Passed |
|---|---:|
| Password hashing and verification | 2 |
| JWT security and validation | 9 |
| User registration API | 4 |
| Login and current-user authentication | 11 |
| Authentication service layer | 10 |
| Database health and session management | 8 |
| API health endpoint | 1 |
| **Total** | **45** |

**Latest verified result: 45 passed, 0 failed.**

The tests cover password hashing, JWT validation, expired and invalid tokens, database health checks, configuration errors, database error sanitization, session cleanup, API health responses, successful registration, duplicate-email rejection, invalid registration input, login credentials, bearer-token current-user requests, inactive and deleted users, and database failure handling.

---

## 🗺️ Development Roadmap

| Phase | Module | Status |
|---|---|---|
| 1 | Project setup and backend foundation | Completed |
| 2 | FastAPI REST API structure | Completed |
| 3 | Supabase PostgreSQL integration | Completed |
| 4 | SQLAlchemy ORM and User model | Completed |
| 5 | Alembic migrations | Completed |
| 6 | Password hashing and JWT security utilities | Completed |
| 7 | User registration API | Completed |
| 8 | Login and authentication APIs | Completed |
| 9 | User authorization and account management | Next |
| 10 | Business profile management APIs | Planned |
| 11 | Marketing campaign management APIs | Planned |
| 12 | Content management APIs | Planned |
| 13 | Analytics and reporting APIs | Planned |
| 14 | Frontend development | Planned |
| 15 | AI agent architecture | Planned |
| 16 | LangChain and LangGraph workflows | Planned |
| 17 | RAG and MCP integrations | Planned |
| 18 | Social media integrations | Planned |
| 19 | Testing, monitoring, and deployment | Planned |

---

## 🤖 Future AI Capabilities

The long-term objective is to introduce intelligent AI agents that can:

- Identify marketing opportunities.
- Research competitors and market trends.
- Generate content ideas and campaign strategies.
- Prepare social media content.
- Analyze marketing performance.
- Recommend growth strategies.
- Execute approved marketing workflows through integrations.

Important actions will follow a human-in-the-loop approval process, keeping business owners in control.

---

## 🤝 Contributing

MarketFlow is currently under active development.

Suggestions, ideas, and feedback are welcome. Project architecture, documentation, and contribution guidelines will continue to evolve.

---

## 📌 Current Project Status

MarketFlow has successfully established its initial backend infrastructure.

**Completed so far:**

- FastAPI backend foundation.
- Supabase PostgreSQL connection.
- SQLAlchemy database setup.
- User database model.
- Alembic migration applied.
- Argon2 password hashing utilities.
- JWT security utilities.
- User registration API implementation.
- User login API implementation.
- Current-user bearer authentication endpoint.
- Automated backend test suite with 45 passing tests.

**Next milestone:** Implement and test user authorization and account-management APIs.

---

**Built with Python, FastAPI, SQLAlchemy, and Supabase PostgreSQL.**