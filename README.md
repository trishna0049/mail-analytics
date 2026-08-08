# MailMind

AI-powered email intelligence platform that turns email threads into structured summaries, actionable tasks, decisions, questions, priorities, and meeting signals.

## 1. Project Title

MailMind is a backend-first email intelligence application that combines FastAPI, MongoDB, and NLP/ML modules to extract useful structure from unstructured email conversations.

## 2. Why This Project?

Email threads often contain the most important work information, but that information is scattered across long conversations, buried in replies, and easy to miss during manual triage. MailMind addresses that gap by converting raw email content into structured outputs such as summaries, extracted tasks, deadlines, decisions, questions, and meeting-related signals.

The result is a system that helps a user quickly understand what matters in a thread and what action is needed next, without manually scanning every message.

## 3. Key Features

- JWT-based authentication with registration, login, and profile retrieval.
- Google OAuth sign-in flow for account creation and token-based access.
- Authenticated email thread creation, retrieval, and processing endpoints.
- AI-assisted thread summarization using a transformer-based summarizer.
- NLP-driven task extraction with owner, deadline, and priority heuristics.
- Decision, question, and meeting detection from email text.
- User-scoped task management with create, read, update, and delete support.
- Search over a user’s stored threads with MongoDB-backed text queries.
- Dockerized backend, frontend, and MongoDB services with CI-tested backend workflows.

## 4. System Architecture

### High-level application architecture

```mermaid
flowchart LR
    U[User] --> FE[React Frontend]
    FE --> API[FastAPI Backend]
    API --> AUTH[JWT / Google OAuth]
    API --> PROC[Email Processing Service]
    PROC --> NLP[spaCy Task + Knowledge Extraction]
    PROC --> SUM[Transformer Summarizer]
    PROC --> PRI[Zero-shot Priority Classifier]
    API --> DB[(MongoDB)]
    FE --> DOCKER[Docker Compose]
    API --> DOCKER
    DB --> DOCKER
    CI[GitHub Actions CI] --> API
```

### Request processing flow

```mermaid
sequenceDiagram
    participant User as User
    participant Frontend as React Frontend
    participant API as FastAPI Backend
    participant DB as MongoDB
    participant NLP as NLP / ML Modules

    User->>Frontend: Create or open email thread
    Frontend->>API: Authenticated request
    API->>DB: Load thread and user-scoped data
    API->>NLP: Run task / decision / summary extraction
    NLP-->>API: Structured insights
    API->>DB: Persist tasks, summary, and metadata
    API-->>Frontend: Return processed results
    Frontend-->>User: Display insights and task board
```

### Deployment topology

```mermaid
flowchart TB
    subgraph Client
        Browser[Browser]
    end

    subgraph DockerCompose
        FrontendContainer[Frontend Container]
        BackendContainer[Backend Container]
        MongoContainer[MongoDB Container]
        RedisContainer[Redis Container]
    end

    Browser --> FrontendContainer
    FrontendContainer --> BackendContainer
    BackendContainer --> MongoContainer
    BackendContainer --> RedisContainer
```

The request flow is intentionally straightforward:

1. A user interacts with the React frontend and authenticates through the backend.
2. Email threads are stored under the authenticated user’s scope in MongoDB.
3. The processing service combines the thread content and sends it through NLP and ML modules.
4. The backend extracts tasks, decisions, questions, and meeting signals.
5. Summaries and priority labels are generated and persisted with the thread and task records.
6. The frontend can then display the processed results and task board state.

## 5. Tech Stack

| Category | Technologies |
|---|---|
| Frontend | React, TypeScript, React Router, Tailwind CSS, TanStack Query |
| Backend | FastAPI, Uvicorn, Python, Pydantic, Motor |
| AI / NLP | spaCy, Transformers, PyTorch |
| Database | MongoDB |
| Authentication | JWT via python-jose, Passlib with bcrypt, Authlib |
| Infrastructure | Docker, Docker Compose, Nginx |
| Testing | pytest, httpx, React Testing Library |
| CI/CD | GitHub Actions |

## 6. AI / NLP Pipeline

The current processing pipeline is lightweight but practical:

```text
Email Thread
↓
Text Combination / Preprocessing
↓
NLP Extraction
├── Tasks
├── Decisions
├── Questions
└── Meeting Information
↓
BART Summarization
↓
Priority Classification
↓
Structured Result
↓
MongoDB
```

### What each component does

- Text combination: the backend joins the thread messages into a single text representation for analysis.
- Task extraction: spaCy is used to detect action-oriented sentences and extract a task description, owner, deadline, and a simple priority estimate.
- Deadline detection: the extractor looks for relative phrases such as "by tomorrow", "next week", "by Friday", and also checks for recognized date/time entities.
- Owner detection: person entities are used as a heuristic signal for the likely owner.
- Decision extraction: regex-based patterns identify sentences such as "we agreed" or "the decision is".
- Question extraction: sentence-level detection captures question-mark sentences.
- Meeting detection: domain keywords such as "meeting", "call", "sync", and timetable entities are used to flag likely meeting-related content.
- Summarization: the repository includes a BART-based summarizer that generates a concise summary from the thread text.
- Priority classification: a zero-shot classifier uses transformer-based labels such as urgent, important, and informational.

This is a useful production-inspired NLP workflow, but it is still heuristic rather than a fully supervised enterprise extraction system.

## 7. Authentication & Security

Authentication is implemented as a JWT-based flow backed by hashed passwords and user-scoped database access.

- Registration creates a new user document and hashes the password with bcrypt.
- Login verifies credentials and issues a JWT access token.
- JWT validation is enforced through the FastAPI dependency used by the protected routes.
- Email thread, task, and search routes require authentication.
- Database queries are scoped by the authenticated user’s ID so one user cannot see or modify another user’s data.
- Google OAuth is also implemented through Authlib and creates a user entry plus an issued JWT.

The backend test suite explicitly verifies that unauthenticated requests receive 401 responses and that cross-user access is blocked.

## 8. API Overview

| Method | Endpoint | Purpose | Auth |
|---|---|---|---|
| POST | /auth/register | Register a new user | No |
| POST | /auth/login | Log in and receive a JWT | No |
| GET | /auth/me | Return the authenticated user profile | Yes |
| GET | /auth/google | Start the Google OAuth flow | No |
| GET | /auth/google/callback | Complete Google OAuth and return to the frontend | No |
| POST | /emails/threads | Create and store a thread | Yes |
| GET | /emails/threads | List threads for the current user | Yes |
| GET | /emails/threads/{thread_id} | Fetch one thread by ID | Yes |
| POST | /emails/threads/{thread_id}/process | Run NLP/ML processing for a thread | Yes |
| GET | /tasks/ | List tasks for the current user | Yes |
| PATCH | /tasks/{task_id} | Update a task status, priority, deadline, or owner | Yes |
| DELETE | /tasks/{task_id} | Delete a task | Yes |
| GET | /search/ | Search threads for the current user | Yes |

## 9. Example Processing Flow

Example input:

```text
John, please finalize the project proposal by tomorrow. We agreed to proceed with the proposal. The client meeting is scheduled for Friday.
```

Representative output structure produced by the current implementation:

- Summary: a concise thread summary generated by the BART-based summarizer.
- Priority: a classifier result such as urgent, important, or informational.
- Tasks: a task entry such as "finalize the project proposal".
- Owner: a detected person name such as John.
- Deadline: a resolved date string such as a derived YYYY-MM-DD value.
- Decisions: a list containing statements such as "We agreed to proceed with the proposal."
- Questions: any question-style sentences detected in the thread.
- Meeting information: meeting flags and extracted time/participant hints when keywords are present.

The exact output depends on the sentence structure and the heuristics used by the NLP pipeline.

## 10. Database Design

The application uses MongoDB through Motor with a single database named mailmind.

### Core collections

- users: stores authentication data and optional Google OAuth metadata.
- threads: stores the original email thread content, extracted insights, processing flags, and summary metadata.
- tasks: stores extracted follow-up tasks associated with a specific thread and user.

### Relationship model

- One user can own many threads.
- One thread can generate many tasks.
- Tasks are always stored with both thread_id and user_id so they remain user-scoped.

The current implementation does not define explicit MongoDB indexes in the codebase; search relies on the MongoDB text query path used by the backend.

## 11. Docker & Local Development

The repository is containerized for local and lightweight deployment workflows.

### Services in docker-compose

- mongo: MongoDB on port 27017
- redis: Redis on port 6379
- backend: FastAPI application on port 8000
- frontend: React build served by Nginx on port 3000

### Start the stack

```bash
docker compose up -d --build
```

### Check container status

```bash
docker compose ps
```

### Stop the stack

```bash
docker compose down
```

### View backend logs

```bash
docker compose logs -f backend
```

## 12. Testing

The backend test suite currently contains 11 pytest tests covering the core behaviors of the application.

### Test categories

- Authentication: registration and login flows, JWT issuance
- Email processing: thread processing and persistence behavior
- NLP: task extraction, deadline handling, decision extraction
- Security: unauthenticated access returns 401, authenticated access succeeds, cross-user access is blocked

There is no coverage report included in the repository at the moment.

## 13. CI/CD

The repository includes a GitHub Actions workflow in .github/workflows/ci.yml.

```text
Push / Pull Request
↓
GitHub Actions
↓
Python setup
↓
Install backend dependencies
↓
Download spaCy model
↓
Run pytest
↓
Pass / Fail
```

The workflow installs the backend requirements, downloads the spaCy model used by the NLP layer, and runs the backend test suite on pushes and pull requests to the main and master branches.

## 14. Project Structure

```text
mail-analytics/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── ml/
│   │   ├── models/
│   │   └── services/
│   ├── tests/
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── public/
│   └── src/
├── .github/
│   └── workflows/
├── docker-compose.yml
└── README.md
```

Key directories:

- backend/app/api: route handlers for auth, emails, tasks, and search
- backend/app/core: configuration, database connection, auth helpers
- backend/app/ml: NLP and ML modules for extraction and summarization
- backend/app/services: orchestration around thread processing
- backend/tests: backend-focused pytest coverage
- frontend/src: React pages, services, and browser-side state

## 15. Setup & Installation

### 1. Clone the repository

```bash
git clone <your-repo-url>
cd mail-analytics
```

### 2. Configure environment variables

Create a file at backend/.env with the variables described below. Do not commit real secrets.

### 3. Install backend dependencies

```bash
cd backend
python -m venv .venv
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m spacy download en_core_web_lg
```

### 4. Install frontend dependencies

```bash
cd ../frontend
npm install
```

### 5. Start MongoDB and Redis

You can either run them locally or use Docker Compose:

```bash
cd ..
docker compose up -d mongo redis
```

### 6. Start the backend

```bash
cd backend
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

### 7. Start the frontend

```bash
cd ../frontend
npm start
```

### 8. Run the tests

```bash
cd ../backend
python -m pytest -v
```

### Docker-based setup

```bash
docker compose up -d --build
```

## 16. Environment Variables

| Variable | Purpose | Required |
|---|---|---|
| MONGODB_URL | MongoDB connection string used by the backend | Yes |
| SECRET_KEY | Signing key for JWT issuance and validation | Yes |
| GMAIL_CLIENT_ID | Google OAuth client ID | Optional for OAuth |
| GMAIL_CLIENT_SECRET | Google OAuth client secret | Optional for OAuth |
| REDIS_URL | Redis connection string defined in config and compose | Optional for now |

## 17. Engineering Highlights

This repository demonstrates several backend and AI engineering decisions that are relevant to recruiters and technical reviewers:

- An asynchronous FastAPI architecture backed by Motor for non-blocking database access.
- JWT-based authentication with user-scoped authorization rules.
- A structured NLP pipeline that converts raw email text into actionable follow-up data.
- Transformer-based summarization and zero-shot prioritization modules.
- MongoDB persistence for threads, tasks, and user records.
- A Dockerized multi-service architecture with a separate frontend and backend.
- Automated CI for backend tests and dependency setup.
- Clear separation between API routes, service orchestration, and ML modules.

## 18. Challenges & Solutions

- Challenge: unstructured email text is difficult to convert into reliable work items. Solution: the project uses spaCy-based sentence analysis and regex-driven heuristics for tasks, deadlines, decisions, and questions.
- Challenge: extracting action items and ownership from natural language is noisy. Solution: the extractor uses entity recognition and action verb detection to produce structured task candidates.
- Challenge: large transformer models can be heavy to load repeatedly. Solution: the summarizer and priority classifier are implemented as singleton-style accessors to avoid redundant initialization.
- Challenge: multi-user data must remain isolated. Solution: every route that reads or writes data is filtered by the authenticated user ID.
- Challenge: AI dependencies can complicate CI. Solution: the workflow installs the required spaCy model and test dependencies before running the suite.

## 19. Future Improvements

The following are realistic next steps and are not yet implemented in the repository:

- Background job processing for thread analysis instead of synchronous processing in the request path.
- Better pagination and filtering for large thread and task collections.
- Caching for repeated summarization or search operations.
- Observability, structured logging, and request tracing.
- Rate limiting and refresh-token support for auth flows.
- Automated deployment and environment-specific configuration management.

## 20. Screenshots / Demo

No screenshots are currently included in the repository. This section can be filled in later with a product demo or UI screenshots.

## 21. License

No license file is currently present in the repository.```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```
- Frontend can be built with:
```bash
npm run build
```
- **Partially Implemented:** No repository-provided reverse proxy config or Kubernetes/cloud deployment manifests.

## Docker Compose
- A runnable Compose stack is included (MongoDB, backend, frontend). See the Docker setup instructions under Installation.

---

## 10. API Documentation

FastAPI provides generated OpenAPI documentation at:
- `/docs` (Swagger UI)
- `/openapi.json`

### Authentication Endpoints

#### POST `/auth/register`
- Description: Register a user with email/password and return JWT.
- Authentication: None
- Request body:
```json
{
  "email": "user@example.com",
  "name": "Jane Doe",
  "password": "StrongPass123"
}
```
- Response 200:
```json
{
  "access_token": "<jwt>",
  "token_type": "bearer",
  "user_id": "<uuid>",
  "name": "Jane Doe",
  "email": "user@example.com"
}
```
- Status codes: `200`, `400`

#### POST `/auth/login`
- Description: Exchange credentials for JWT.
- Authentication: None
- Request type: `application/x-www-form-urlencoded`
- Fields: `username` (email), `password`
- Status codes: `200`, `401`

#### GET `/auth/me`
- Description: Return current authenticated user from bearer token.
- Authentication: Bearer token required.
- Status codes: `200`, `401`

#### GET `/auth/google`
- Description: Initiate Google OAuth redirect.
- Authentication: None

#### GET `/auth/google/callback`
- Description: Handle OAuth callback, upsert user, store Gmail token, issue internal JWT, redirect to frontend callback.
- Authentication: OAuth callback state/session driven.

### Email Endpoints

#### POST `/emails/threads`
- Description: Persist an email thread document.
- Authentication: **Partially Implemented** (no JWT guard in route).
- Request body: `EmailThread` payload.
- Status codes: `200`, validation errors from FastAPI.

#### GET `/emails/threads`
- Description: List threads for `user_id` with pagination.
- Query params: `user_id`, `skip` (default `0`), `limit` (default `20`).
- Authentication: **Partially Implemented**.

#### GET `/emails/threads/{thread_id}`
- Description: Fetch one thread by thread ID.
- Status codes: `200`, `404`.
- Authentication: **Partially Implemented**.

#### POST `/emails/threads/{thread_id}/process`
- Description: Run NLP pipeline and persist extracted tasks + insights.
- Query params: `user_id`.
- Status codes: `200`, `404`.
- Authentication: **Partially Implemented**.

### Task Endpoints

#### GET `/tasks/`
- Description: List tasks by `user_id` and optional `status`.
- Query params: `user_id`, optional `status`.
- Status codes: `200`.
- Authentication: **Partially Implemented**.

#### PATCH `/tasks/{task_id}`
- Description: Update mutable task fields (`status`, `priority`, `deadline`, `owner`).
- Status codes: `200`, `404`.
- Authentication: **Partially Implemented**.

#### DELETE `/tasks/{task_id}`
- Description: Delete a task by ID.
- Status codes: `200`, `404`.
- Authentication: **Partially Implemented**.

### Search Endpoint

#### GET `/search/`
- Description: Text search over threads for a user.
- Query params: `query`, `user_id`.
- Status codes: `200`.
- Authentication: **Partially Implemented**.
- Implementation note: requires MongoDB text index on searchable thread fields.

---

## 11. Database Design

The application uses MongoDB with document collections inferred from route and service logic.

### Collections
- `users`: account records for local auth and Google OAuth identities.
- `threads`: stored email thread payloads and post-processing insights.
- `tasks`: extracted actionable items tied to thread and user IDs.

### Relationship Model
- One user can own many threads.
- One user can own many tasks.
- One thread can generate many tasks through `process_thread`.

### Schema characteristics
- IDs are application-assigned UUID strings.
- Thread `_id` is set to `thread_id` on insert.
- Task `_id` is generated per extracted task.

---

## 12. AI & NLP Pipeline

This section describes only active behavior verified in the codebase.

### Current active pipeline (`/emails/threads/{thread_id}/process`)
1. Collect all message bodies from the target thread.
2. Concatenate bodies into one text block.
3. Run `TaskExtractor.extract_tasks`:
   - Parses sentences with spaCy.
   - Detects action-oriented sentences via verb lemmas.
   - Extracts candidate owner using PERSON entities.
   - Resolves deadlines using regex patterns + DATE/TIME entities.
   - Assigns heuristic priority (`high`/`medium`/`low`).
4. Run `KnowledgeExtractor.extract`:
   - Flags decision statements by regex patterns.
   - Captures question sentences ending with `?`.
   - Detects meeting context by keywords.
   - Extracts meeting times/participants via entities.
5. Persist each extracted task in `tasks` collection.
6. Update thread document with decisions, questions, meeting metadata, task IDs, and processing flags.

### Present but not currently integrated in processing route
- `ThreadSummarizer` (Transformers BART summarization)
- `PriorityClassifier` (Transformers zero-shot classification)

These modules are implemented but not called by `email_processor.process_thread`.

### Error handling and resilience
- Route-level `404` when thread does not exist.
- NLP functions largely rely on best-effort extraction.
- No explicit confidence scoring or probabilistic thresholds are currently returned.

### Functional limitations (current state)
- No thread chunk scoring, ranking, or confidence outputs.
- No model fallback strategy for missing NLP models.
- No asynchronous queue for long-running inference workloads.
- No deduplication strategy for repeated thread processing beyond sentence-level uniqueness in task extraction.

---

## 13. Authentication & Security

### Implemented
- JWT creation with expiration (`24h`) and HS256 signing.
- Password hashing/verification using Passlib bcrypt context.
- OAuth2 password form login endpoint.
- Google OAuth integration via Authlib.
- Session middleware enabled for OAuth flow handling.
- CORS allowlist for local frontend origins.

### Partially Implemented / Security gaps
- JWT enforcement is currently applied to `/auth/me` only; main business routes are unauthenticated.
- Frontend stores JWT in `localStorage` (common but XSS-sensitive pattern).
- OAuth callback returns JWT via query parameters in redirect URL.
- No explicit CSRF strategy beyond framework/session behavior for OAuth handshake.
- No role/permission model in current API surface.

### Secret management guidance
- Use `.env` with placeholder values locally.
- Do not commit real OAuth secrets or JWT secrets.
- Rotate keys/tokens if leaked.

---

## 14. Performance Considerations

### Implemented optimizations
- Async FastAPI route handlers and async MongoDB driver usage.
- Pagination controls on thread listing (`skip`, `limit`).
- Bounded result sizes on search and task retrieval.

### Partially Implemented or absent
- No managed MongoDB index creation in startup flow.
- No caching layer in the request path.
- No background task queue currently used (Celery dependency present, workers package empty).
- No load/perf test suite in repository.

---

## 15. CI/CD

**Implemented**

Current repository state:
- `.github/workflows/ci.yml` runs the backend test suite on push/PR to `main` or `master`.
- The workflow installs backend dependencies, downloads the spaCy `en_core_web_lg` model, and runs `pytest`.
- `docker-compose.yml` provides a full local stack (MongoDB, backend, frontend).

### Planned CI/CD architecture (recommended)
```mermaid
flowchart LR
    PR[Pull Request] --> Lint[Lint & Type Checks]
    Lint --> Test[Unit/API Tests]
    Test --> Build[Build Frontend + Backend Artifacts]
    Build --> Security[Dependency & Secret Scans]
    Security --> Deploy[Deploy to Staging/Production]
```

---

## 16. Testing

### Current state
- Frontend includes CRA/Jest scaffolding and a default test file.
- Backend includes a pytest suite covering NLP extraction (`tests/test_nlp.py`), auth JWT flow (`tests/test_auth.py`), and thread processing (`tests/test_email_processing.py`).
- Backend tests run automatically in CI via `.github/workflows/ci.yml`.

### Practical coverage level
- **Implemented:** Backend NLP, auth, and email-processing unit tests.
- **Partially Implemented:** Frontend test appears scaffold/default and not aligned with current UI behavior.

### Commands
```bash
# Frontend tests
cd frontend
npm test

# Backend tests
cd backend
python -m pytest -v
```

---

## 17. Contributing

1. Fork and clone the repository.
2. Configure environment variables in `backend/.env` using safe placeholders.
3. Set up backend and frontend dependencies.
4. Create a feature branch:
   ```bash
   git checkout -b feat/your-feature-name
   ```
5. Make changes with clear commits.
6. Verify locally (backend startup, frontend startup, and any available tests).
7. Open a pull request with:
   - Scope summary
   - Testing evidence
   - Known limitations

### Suggested contribution priorities
- Add route-level JWT protection to non-auth endpoints.
- Integrate summarization and classifier modules into processing flow.
- Add MongoDB index bootstrap logic for search.
- Implement CI workflows and container setup.
- Expand backend and frontend test coverage.

---

## Implementation Status Summary

| Area | Status |
|---|---|
| Core API scaffolding | Implemented |
| Thread persistence and retrieval | Implemented |
| NLP extraction (tasks/decisions/questions/meeting) | Implemented |
| JWT auth issuance and validation helper | Implemented |
| Google OAuth sign-in path | Implemented |
| Full route-level auth enforcement | Partially Implemented |
| Summarization + zero-shot prioritization in live pipeline | Partially Implemented |
| Search index automation | Partially Implemented |
| Docker Compose runtime | Implemented |
| CI/CD automation | Implemented |
| Automated test suite | Implemented |

---

## Recruiter and Interviewer Notes

This repository demonstrates:
- End-to-end full-stack integration (React + FastAPI + MongoDB).
- Practical NLP feature engineering with deterministic extraction logic.
- Authentication architecture combining JWT and third-party OAuth.
- Clear extension points where production hardening is still required.

It is best described as a strong functional prototype with production-oriented architecture, plus clearly identifiable hardening tasks for deployment-grade readiness.
