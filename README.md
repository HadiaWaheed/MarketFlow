# MarketFlow 🚀

**An AI-Powered Marketing Growth Platform**

MarketFlow is an AI-powered marketing growth platform designed to help businesses manage their marketing operations, organize campaigns, create content, and understand their marketing performance through a unified platform.

The project combines a **FastAPI backend, React frontend, and Supabase PostgreSQL database**, with a long-term vision of integrating AI agents, intelligent workflows, and external marketing platforms.

> **Project Status:** Active Development  
> **Current Milestone:** Backend APIs, Supabase Integration, Authentication, and React Frontend Foundation Completed.

---

## 🎯 Project Vision

MarketFlow aims to help businesses:

- Discover marketing opportunities.
- Manage business profiles and marketing campaigns.
- Create and organize marketing content.
- Monitor marketing performance and analytics.
- Generate marketing strategies using AI.
- Automate repetitive marketing workflows.
- Connect with social media and external marketing platforms.
- Use AI agents with human approval before important actions.

AI-powered capabilities will be introduced progressively as the platform evolves.

---

## 🛠️ Technology Stack

### Backend

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| FastAPI | REST API development |
| SQLAlchemy | Database ORM |
| Alembic | Database migrations |
| Pydantic Settings | Application configuration |
| Psycopg 3 | PostgreSQL driver |
| Argon2 | Password hashing |
| PyJWT | JWT authentication |
| Pytest | Backend testing |
| HTTPX | API testing |

### Frontend

| Technology | Purpose |
|---|---|
| React 19 | User interface |
| TypeScript | Type safety |
| Vite | Development and build tooling |
| Tailwind CSS | Styling |
| Framer Motion | UI animations |
| Three.js | 3D visual elements |
| React Three Fiber | 3D rendering in React |
| React Router | Client-side routing |
| TanStack Query | Server-state management |
| Recharts | Analytics visualizations |
| Lucide React | Icons |
| Vitest | Frontend testing |
| Testing Library | Component testing |
| Oxlint | Code linting |

### Database

- **Supabase PostgreSQL** – Managed relational database.
- SQLAlchemy ORM for database operations.
- Alembic for schema migrations.

### Planned AI Technologies

- LangChain
- LangGraph
- LangSmith
- Retrieval-Augmented Generation (RAG)
- Model Context Protocol (MCP)
- Large Language Models (LLMs)
- External AI and social media APIs

---

## 🏗️ Architecture

MarketFlow follows a modular full-stack architecture.

```text
                 MARKETFLOW
                     |
          React + TypeScript Frontend
                     |
              REST API Requests
                     |
              FastAPI Backend
                     |
       +-------------+-------------+
       |             |             |
   Authentication  Business     Marketing
       |            Management   Management
       |             |             |
       +-------------+-------------+
                     |
               SQLAlchemy ORM
                     |
              Supabase PostgreSQL
                     |
              Persistent Data
```

The frontend communicates with the backend through REST APIs. The backend manages authentication, business data, campaigns, content, and analytics.

---

## 📁 Project Structure

```text
MarketFlow/
│
├── backend/
│   ├── alembic/
│   │   └── versions/
│   ├── app/
│   │   ├── api/
│   │   │   └── v1/
│   │   │       ├── endpoints/
│   │   │       └── router.py
│   │   ├── config/
│   │   ├── core/
│   │   ├── db/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   └── main.py
│   ├── tests/
│   └── alembic.ini
│
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── assets/
│   │   ├── components/
│   │   │   ├── layout/
│   │   │   ├── theme/
│   │   │   └── ui/
│   │   ├── features/
│   │   │   └── auth/
│   │   ├── lib/
│   │   ├── pages/
│   │   ├── styles/
│   │   ├── test/
│   │   ├── types/
│   │   ├── App.tsx
│   │   └── main.tsx
│   ├── package.json
│   └── vite.config.ts
│
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

*Note: This is a representative structure. Individual modules contain additional files and components.*

---

## ⚙️ Getting Started

### 1. Clone the Repository

```bash
git clone https://github.com/HadiaWaheed/MarketFlow.git
cd MarketFlow
```

### 2. Backend Setup

Create a virtual environment:

```powershell
python -m venv .venv
```

Activate it:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

### 3. Configure Environment Variables

Create a `.env` file in the project root.

Use `.env.example` as a reference.

```env
DATABASE_URL="YOUR_SUPABASE_POSTGRESQL_CONNECTION_URL"
JWT_SECRET_KEY="YOUR_GENERATED_SECRET"
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=30
ALLOWED_CORS_ORIGINS="http://localhost:5173,http://127.0.0.1:5173"
```

Generate a secure JWT secret:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

**Security Notes:**

- Never commit `.env`.
- Never expose database passwords or JWT secrets.
- Keep `.env.example` free of real credentials.
- MarketFlow uses Supabase PostgreSQL as its managed database.

### 4. Apply Database Migrations

From the project root:

```powershell
python -m alembic -c backend/alembic.ini upgrade head
```

### 5. Run the Backend

From the project root:

```powershell
uvicorn app.main:app --app-dir backend --reload
```

Backend URL:

`http://127.0.0.1:8000`

API documentation:

- Swagger: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

### 6. Frontend Setup

Open another terminal:

```powershell
cd frontend
npm install
```

Create a frontend `.env` using `.env.example`:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000/api/v1
```

Run the frontend:

```powershell
npm run dev
```

The frontend is available at:

`http://localhost:5173`

---

## 🔌 Backend API Endpoints

All versioned API endpoints use the `/api/v1` prefix.

### Health

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/v1/health` | API health check |
| GET | `/api/v1/health/database` | Database connectivity check |

### Authentication

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/v1/auth/register` | Register a new account |
| POST | `/api/v1/auth/login` | Authenticate and receive an access token |
| GET | `/api/v1/auth/me` | Retrieve the authenticated user |

### User Management

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/v1/users/me` | Retrieve user profile |
| PATCH | `/api/v1/users/me` | Update user profile |
| POST | `/api/v1/users/me/password` | Change account password |

### Business Management

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/v1/businesses/` | Create a business |
| GET | `/api/v1/businesses/` | List businesses |
| GET | `/api/v1/businesses/{business_id}` | Retrieve a business |
| PATCH | `/api/v1/businesses/{business_id}` | Update a business |
| DELETE | `/api/v1/businesses/{business_id}` | Delete a business |

### Campaign Management

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/v1/businesses/{business_id}/campaigns/` | Create a campaign |
| GET | `/api/v1/businesses/{business_id}/campaigns/` | List business campaigns |
| GET | `/api/v1/campaigns/{campaign_id}` | Retrieve a campaign |
| PATCH | `/api/v1/campaigns/{campaign_id}` | Update a campaign |
| DELETE | `/api/v1/campaigns/{campaign_id}` | Delete a campaign |

### Content Management

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/v1/businesses/{business_id}/content/` | Create content |
| GET | `/api/v1/businesses/{business_id}/content/` | List business content |
| GET | `/api/v1/content/{content_id}` | Retrieve content |
| PATCH | `/api/v1/content/{content_id}` | Update content |
| DELETE | `/api/v1/content/{content_id}` | Delete content |

### Analytics

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/v1/businesses/{business_id}/analytics/overview` | Business analytics overview |
| GET | `/api/v1/businesses/{business_id}/analytics/campaigns` | Campaign analytics |
| GET | `/api/v1/businesses/{business_id}/analytics/content` | Content analytics |

Protected endpoints require an authenticated bearer access token.

---

## 🗄️ Database Architecture

MarketFlow uses **Supabase PostgreSQL**.

The database foundation includes:

- SQLAlchemy engine and session management.
- Environment-based database configuration.
- Database session dependency.
- Database health monitoring.
- Declarative ORM base.
- Alembic migration management.
- User, Business, Campaign, and Content data models.

### Database Models

| Model | Purpose |
|---|---|
| User | User accounts and authentication |
| Business | Business profile information |
| Campaign | Marketing campaign records |
| Content | Marketing content records |

Database migrations are managed through Alembic.

Check migration status:

```powershell
python -m alembic -c backend/alembic.ini current
```

Apply migrations:

```powershell
python -m alembic -c backend/alembic.ini upgrade head
```

---

## 🔐 Security

Implemented security features include:

- Argon2 password hashing.
- JWT access-token creation and verification.
- HS256 JWT signature validation.
- JWT secret strength validation.
- Bearer-token authentication.
- Protected API endpoints.
- Authenticated user retrieval.
- User-specific data access controls.
- Inactive and deleted user rejection.
- Database error sanitization.
- Configurable CORS origins.
- Frontend token handling through session storage.
- Automatic handling of unauthorized API responses.

The frontend uses an authorization bearer token for authenticated API requests. Tokens are stored in browser session storage rather than local storage.

---

## 🖥️ Frontend Features

The React frontend foundation has been implemented with the following features:

- Login and registration pages.
- Authentication provider and protected routes.
- Application shell and navigation.
- Dashboard page.
- Business management interface.
- Campaign management interface.
- Content management interface.
- Analytics page.
- Account settings page.
- Light and dark theme support.
- Reusable UI components.
- API client integration.
- TypeScript API types.
- Lazy-loaded application routes.
- Motion and 3D visual components.

The frontend is connected to the FastAPI backend. Data-driven sections use API integration rather than relying on hardcoded demonstration metrics.

---

## 🧪 Testing and Code Quality

### Backend Testing

Run the backend test suite:

```powershell
python -m pytest backend/tests -v
```

**Previously verified backend result:** 78 tests passed.

### Frontend Testing

Run frontend tests:

```powershell
cd frontend
npm run test
```

**Latest verified result:**

| Test File | Passed |
|---|---:|
| API tests | 3 |
| Authentication provider tests | 3 |
| **Total** | **6** |

### Frontend Linting

```powershell
npm run lint
```

**Latest verified result:** 0 warnings and 0 errors.

### Production Build

```powershell
npm run build
```

**Latest verified result:** TypeScript compilation and Vite production build completed successfully.

The build currently reports a large JavaScript chunk warning, which is a future performance-optimization task.

---

## 🗺️ Development Roadmap

| Phase | Module | Status |
|---|---|---|
| 1 | Project setup and backend foundation | Completed |
| 2 | FastAPI REST API architecture | Completed |
| 3 | Supabase PostgreSQL integration | Completed |
| 4 | SQLAlchemy ORM and database models | Completed |
| 5 | Alembic migrations | Completed |
| 6 | Password hashing and JWT security | Completed |
| 7 | User registration and login | Completed |
| 8 | User profile and account management APIs | Completed |
| 9 | Business management APIs | Completed |
| 10 | Campaign management APIs | Completed |
| 11 | Content management APIs | Completed |
| 12 | Business analytics APIs | Completed |
| 13 | React and TypeScript frontend foundation | Completed |
| 14 | Frontend authentication integration | Completed |
| 15 | Frontend testing, linting, and production build | Completed |
| 16 | Frontend UI refinement and performance optimization | In Progress |
| 17 | Advanced dashboard and UX improvements | Planned |
| 18 | AI agent architecture | Planned |
| 19 | LangChain and LangGraph workflows | Planned |
| 20 | RAG and MCP integrations | Planned |
| 21 | Social media integrations | Planned |
| 22 | Testing, monitoring, and deployment | Planned |

---

## 🤖 Future AI Capabilities

The long-term goal is to introduce intelligent AI agents that can:

- Identify marketing opportunities.
- Research competitors and market trends.
- Generate marketing content and campaign strategies.
- Recommend business growth opportunities.
- Analyze campaign and content performance.
- Prepare social media publishing workflows.
- Integrate with external marketing platforms.

Important business actions will follow a **human-in-the-loop approval process**, allowing business owners to review and approve actions before execution.

---

## 📌 Current Project Status

MarketFlow has progressed from a backend-only foundation into a full-stack application.

### Completed

- FastAPI backend.
- Supabase PostgreSQL integration.
- SQLAlchemy ORM and Alembic migrations.
- Authentication and account-management APIs.
- Business, Campaign, and Content CRUD APIs.
- Analytics APIs.
- React 19 and TypeScript frontend.
- Authentication and protected routes.
- Frontend API integration.
- Dashboard and application modules.
- Light and dark themes.
- Frontend automated tests.
- Linting and production build verification.

### Current Focus

**Frontend UI refinement, dashboard experience, responsive design, and performance optimization.**

### Future Direction

The next major development stage is to transform MarketFlow into an intelligent marketing platform with AI agents, RAG, MCP, and external integrations.

---

## 🤝 Contributing

MarketFlow is an actively developed project.

Suggestions, feedback, and contributions are welcome as the architecture and features continue to evolve.

---

**Built with Python, FastAPI, React, TypeScript, and Supabase PostgreSQL.**