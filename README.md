# Spy Cat Agency API

A RESTful API management system for the Spy Cat Agency to manage spy cats, missions, and targets.

## Features

- **Spy Cat Management**: Create, list, retrieve, update (salary), and delete spy cats
- **Mission Management**: Create missions with targets, list, retrieve, delete, and assign cats
- **Target Management**: Retrieve and update targets (notes and completion status)
- **Breed Validation**: Integration with TheCatAPI to validate cat breeds
- **Business Rules**:
  - One cat can only have one active mission at a time
  - Missions must have 1-3 targets
  - Notes are frozen once a target or mission is complete
  - Missions auto-complete when all targets are marked complete
  - Missions cannot be deleted if assigned to a cat

## Tech Stack

- **FastAPI**: Modern, fast web framework for building APIs
- **SQLAlchemy**: SQL toolkit and ORM
- **Pydantic**: Data validation using Python type annotations
- **Alembic**: Database migration tool
- **PostgreSQL**: Primary database
- **httpx**: Async HTTP client for external API calls

## Prerequisites

- Docker
- Docker Compose

## Setup and Installation

### 1. Configure Environment Variables

Create a `.env` file in the project root by copying the example file:

```bash
cp .env.example .env
```

Then edit `.env` file with your own values:

```env
POSTGRES_USER=your_username
POSTGRES_PASSWORD=your_password
POSTGRES_DB=spycat_db
POSTGRES_PORT=5432
POSTGRES_HOST=db
```

### 2. Start the Application

```bash
# Build and start all services (API + PostgreSQL)
docker-compose up -d

# View logs
docker-compose logs -f

# View API logs only
docker-compose logs -f app

# View database logs only
docker-compose logs -f db
```

### 3. Access the Application

Once the services are running, you can access:

- **API**: http://localhost:8000
- **Swagger UI (Interactive API Docs)**: http://localhost:8000/docs

### 4. Stop the Application

```bash
# Stop all services
docker-compose down

# Stop and remove volumes (clears database)
docker-compose down -v
```

## API Documentation

The complete API documentation is available at `/docs` endpoint when the application is running. You can also access the Postman collection:

**[View Postman Collection](https://www.postman.com/security-technologist-5388212/workspace/kitty-agency/collection/34628669-f57c9913-f4a6-4514-b5b9-ba46eb237a2c?action=share&source=copy-link&creator=34628669)**

