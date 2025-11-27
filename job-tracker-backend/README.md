# 🚀 Job Application Tracker - Backend API

A modern, production-ready REST API built with FastAPI, SQLAlchemy ORM, and clean architecture principles.

## ✨ Features

- 🎯 **RESTful API** - Full CRUD operations for job applications
- 🏗️ **Clean Architecture** - Separation of concerns with layered design
- 🔍 **Advanced Filtering** - Search by company, filter by status
- 📊 **Statistics** - Track application metrics
- 🔐 **Type Safety** - Pydantic validation on all endpoints
- 📚 **Auto Documentation** - Interactive Swagger UI & ReDoc
- 🗃️ **SQLAlchemy ORM** - No raw SQL queries
- ⚡ **Fast & Async** - Built on FastAPI's async capabilities
- 🧪 **Testable** - Repository pattern for easy mocking
- 🔄 **API Versioning** - Prepared for future versions

## 🏗️ Architecture

```
app/
├── core/                    # Core functionality (database, security)
├── models/                  # SQLAlchemy ORM models
├── schemas/                 # Pydantic schemas for validation
├── repositories/            # Database operations (Repository pattern)
├── api/v1/                  # API version 1
│   ├── endpoints/          # Route handlers
│   └── router.py           # Route aggregation
├── config.py               # Configuration management
├── dependencies.py         # Dependency injection
└── main.py                 # Application factory
```

### Architecture Layers

| Layer | Responsibility | Example |
|-------|---------------|---------|
| **API** | HTTP request/response handling | `endpoints/applications.py` |
| **Repository** | Database operations | `repositories/application.py` |
| **Models** | Database schema (ORM) | `models/application.py` |
| **Schemas** | Data validation | `schemas/application.py` |
| **Core** | Infrastructure (DB, config) | `core/database.py` |

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- pip
- Virtual environment (recommended)

### Installation

```bash
# Clone the repository
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env

# Start the server
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

## 📚 API Documentation

Once the server is running, access the interactive documentation:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🔌 API Endpoints

### Health Check
```http
GET /api/v1/health
```

### Applications

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/v1/applications` | Get all applications (paginated) |
| `GET` | `/api/v1/applications/{id}` | Get single application |
| `POST` | `/api/v1/applications` | Create new application |
| `PUT` | `/api/v1/applications/{id}` | Update application |
| `DELETE` | `/api/v1/applications/{id}` | Delete application |
| `GET` | `/api/v1/applications/search/company/{name}` | Search by company |
| `GET` | `/api/v1/applications/filter/status/{status}` | Filter by status |
| `GET` | `/api/v1/stats` | Get application statistics |

## 📝 Request/Response Examples

### Create Application

**Request:**
```http
POST /api/v1/applications
Content-Type: application/json

{
  "company_name": "Google",
  "date_applied": "2024-11-27",
  "status": "In Progress",
  "contacts": [
    {
      "name": "Jane Smith",
      "linkedin_url": "https://linkedin.com/in/janesmith"
    }
  ]
}
```

**Response:**
```json
{
  "id": 1,
  "company_name": "Google",
  "date_applied": "2024-11-27",
  "status": "In Progress",
  "created_at": "2024-11-27T10:30:00.000000",
  "updated_at": "2024-11-27T10:30:00.000000",
  "contacts": [
    {
      "id": 1,
      "name": "Jane Smith",
      "linkedin_url": "https://linkedin.com/in/janesmith"
    }
  ]
}
```

### Get Statistics

**Request:**
```http
GET /api/v1/stats
```

**Response:**
```json
{
  "total_applications": 42,
  "by_status": {
    "in_progress": 15,
    "interview": 8,
    "rejected": 12,
    "ghosted": 5,
    "offer": 2
  }
}
```

## 🗄️ Database

### Models

**Application**
- `id`: Primary key
- `company_name`: Company name (indexed)
- `date_applied`: Application date
- `status`: Current status (indexed)
- `created_at`: Creation timestamp
- `updated_at`: Last update timestamp
- `contacts`: One-to-many relationship

**Contact**
- `id`: Primary key
- `application_id`: Foreign key to Application
- `name`: Contact name
- `linkedin_url`: LinkedIn profile URL (optional)

### Status Options

- `In Progress` - Application submitted
- `Interview Step 1` - First interview
- `Interview Step 2` - Second interview
- `Interview Step 3` - Third interview
- `Interview Step 4` - Fourth interview
- `Ghosted` - No response from company
- `Rejected` - Application rejected
- `Offer` - Job offer received

## ⚙️ Configuration

Environment variables can be set in `.env` file:

```bash
# App Configuration
APP_NAME=Job Application Tracker API
APP_VERSION=1.0.0
APP_DESCRIPTION=API for tracking job applications

# Database
DATABASE_URL=sqlite:///./job_tracker.db

# CORS Origins (comma-separated)
CORS_ORIGINS=http://localhost:5173,http://localhost:3000

# API Configuration
API_V1_PREFIX=/api/v1
```

## 🧪 Testing

Run the test suite:

```bash
# Install test dependencies
pip install -r requirements-test.txt

# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/test_repositories.py

# Run with verbose output
pytest -v
```

## 📦 Project Structure

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py                      # Application factory
│   ├── config.py                    # Configuration
│   ├── dependencies.py              # Dependency injection
│   │
│   ├── core/
│   │   ├── __init__.py
│   │   └── database.py              # Database engine & session
│   │
│   ├── models/
│   │   ├── __init__.py
│   │   └── application.py           # SQLAlchemy models
│   │
│   ├── schemas/
│   │   ├── __init__.py
│   │   └── application.py           # Pydantic schemas
│   │
│   ├── repositories/
│   │   ├── __init__.py
│   │   └── application.py           # Database operations
│   │
│   └── api/
│       ├── __init__.py
│       └── v1/
│           ├── __init__.py
│           ├── router.py            # API router
│           └── endpoints/
│               ├── __init__.py
│               ├── applications.py  # Application endpoints
│               └── health.py        # Health check
│
├── tests/
│   ├── __init__.py
│   ├── conftest.py                  # Pytest fixtures
│   ├── test_repositories.py         # Repository tests
│   └── test_api.py                  # API endpoint tests
│
├── .env                             # Environment variables
├── .env.example                     # Example environment file
├── requirements.txt                 # Production dependencies
├── requirements-test.txt            # Test dependencies
└── README.md
```

## 🔧 Development

### Adding a New Endpoint

1. **Create schema** in `app/schemas/`
2. **Add repository method** in `app/repositories/`
3. **Create endpoint** in `app/api/v1/endpoints/`
4. **Write tests** in `tests/`

### Database Migrations

For production, consider using Alembic:

```bash
# Install Alembic
pip install alembic

# Initialize
alembic init alembic

# Create migration
alembic revision --autogenerate -m "Add new field"

# Run migration
alembic upgrade head
```

## 🚢 Deployment

### Using Docker

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app/ ./app/
COPY .env .

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Production Considerations

- [ ] Use PostgreSQL instead of SQLite
- [ ] Add authentication (JWT)
- [ ] Implement rate limiting
- [ ] Add logging with proper levels
- [ ] Set up monitoring (Sentry, etc.)
- [ ] Use environment-specific configs
- [ ] Add database migrations (Alembic)
- [ ] Implement caching (Redis)
- [ ] Add CI/CD pipeline
- [ ] Set up SSL/HTTPS
