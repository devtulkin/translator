# Zakovat Tournaments Platform

This repository contains a full-stack monorepo scaffold for the **Zakovat Tournaments Platform**. It comprises a Django REST Framework backend, a Next.js + TypeScript frontend, shared development tooling, and Docker-based local infrastructure.

## Stack Overview

| Area       | Choice | Notes |
|------------|--------|-------|
| Backend    | Django 5 + Django REST Framework | Managed by Poetry. Includes pytest, mypy, black, and isort tooling.
| Frontend   | Next.js 14 + React 18 + TypeScript | Managed with npm. Uses ESLint, Prettier, and Jest + Testing Library.
| Data       | PostgreSQL 15 | Provisioned via Docker Compose.
| Tooling    | Pre-commit hooks, GitHub Actions CI | Automated linting, testing, and Docker smoke builds.

## Repository Structure

```
.
├── backend/          # Django project and API code
├── frontend/         # Next.js application
├── docker-compose.yml
├── .github/workflows # CI pipelines
└── README.md         # This document
```

## Getting Started

### 1. Environment Variables

Each application ships with an `.env.local.example`. Copy these to create your local configuration:

```bash
cp backend/.env.local.example backend/.env.local
cp frontend/.env.local.example frontend/.env.local
```

Update the values as required. The defaults are suitable for local development.

### 2. Installing Tooling

Backend dependencies are managed by [Poetry](https://python-poetry.org/):

```bash
cd backend
poetry install
```

Frontend dependencies use npm:

```bash
cd frontend
npm install
```

### 3. Running Locally with Docker Compose

The project includes a multi-service Compose stack:

```bash
docker compose up --build
```

Services:

- **backend** – Django API available at [http://localhost:8000](http://localhost:8000)
- **frontend** – Next.js app available at [http://localhost:3000](http://localhost:3000)
- **db** – PostgreSQL database exposed on port `5432`

### 4. Linting & Tests

#### Backend

```bash
poetry run black .
poetry run isort .
poetry run mypy .
poetry run pytest
```

#### Frontend

```bash
npm run lint
npm run test
npm run format
```

### 5. Pre-commit Hooks

Install the hooks after dependencies are in place:

```bash
pre-commit install
```

Hooks will run formatting, typing, linting, and tests for both backend and frontend prior to commits.

### 6. Continuous Integration

GitHub Actions workflows cover:

- Backend linting, typing, and testing
- Frontend linting and testing
- Docker build smoke checks for the Compose services

## Next Steps

- Begin implementing backend API endpoints inside `backend/apps`
- Expand frontend pages and components in `frontend/`
- Extend test coverage as features are added

Happy hacking!
