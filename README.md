# MailMind

Production-oriented AI-assisted email intelligence platform for extracting actionable tasks and communication insights from email threads.

## 1. Project Title
**MailMind**  
AI-assisted email intelligence platform for thread analysis, task extraction, and searchable team context.

---

## 2. Overview
Modern teams spend significant time triaging email threads, identifying responsibilities, and tracking follow-ups. MailMind addresses this by combining a FastAPI backend, MongoDB persistence, and NLP pipelines to convert unstructured thread content into structured outputs (tasks, decisions, questions, and meeting signals).

### Problem this project targets
- High-volume inboxes create manual overhead for extracting action items.
- Critical follow-ups can be lost inside long thread history.
- Teams need faster context retrieval across prior communication.

### Business and technical value
- Reduces manual parsing of email content into work items.
- Centralizes thread-level intelligence in a queryable backend.
- Demonstrates a practical AI application architecture spanning auth, APIs, persistence, and frontend UX.

---

## 3. Key Features

### Authentication
- Email/password registration and login with JWT token issuance.
- Google OAuth sign-in flow using Authlib and OpenID Connect metadata.
- User profile retrieval endpoint (`/auth/me`) with token validation.
- **Partially Implemented:** Most non-auth API routes are not protected by JWT dependencies yet.

### Email Processing
- Create and store email threads (`/emails/threads`).
- Fetch thread list with pagination (`skip`, `limit`).
- Fetch thread by thread ID.
- Trigger AI processing for a thread (`/emails/threads/{thread_id}/process`).

### AI & NLP
- spaCy-based task extraction from email content.
- Heuristic owner extraction (PERSON entities).
- Relative deadline parsing (e.g., "by tomorrow", "next week").
- Priority estimation based on urgency/importance keywords.
- Decision sentence extraction via regex patterns.
- Question extraction from sentence punctuation.
- Meeting signal detection with entity extraction for times/participants.
- **Partially Implemented:** Hugging Face summarization and zero-shot priority classifier modules exist but are not wired into the thread-processing flow.

### Search
- Full-text search endpoint over stored threads using MongoDB `$text` query.
- **Partially Implemented:** No automatic text-index creation is present in code.

### Task Management
- Task retrieval by user with optional status filtering.
- Task updates (status, priority, deadline, owner).
- Task deletion.

### Backend
- FastAPI application with modular routers.
- Async MongoDB client via Motor.
- Centralized settings via `pydantic-settings`.
- OpenAPI schema and Swagger UI automatically available through FastAPI.

### Frontend
- React + TypeScript UI with route-based pages.
- Auth context with local session persistence in `localStorage`.
- React Query for data fetching and mutation invalidation.
- Dashboard, thread view, search, kanban-like task board, and sample demo loader.
- **Partially Implemented:** Some pages use hardcoded `user-001` instead of authenticated user context.

### Security
- Password hashing with Passlib (`bcrypt`).
- JWT generation and decoding with JOSE.
- CORS configuration for local frontend origins.
- Session middleware for OAuth handshake.
- **Partially Implemented:** OAuth callback currently places JWT in URL query string; route-level authorization is inconsistent.

### Performance
- Async API handlers across the backend.
- Query limits (`limit` on threads and search, fixed cap on tasks).
- Lightweight processing pipeline for rule-based extraction.
- **Partially Implemented:** No caching layer, queue workers, or indexing automation currently active.

### DevOps
- Environment-driven configuration supported.
- Dependency manifests for frontend and backend are present.
- **Partially Implemented:** `docker-compose.yml` is currently empty; no CI workflow files are present.

---

## 4. System Architecture

### High-Level Architecture
```mermaid
flowchart LR
    U[User] --> FE[React Frontend]
    FE --> API[FastAPI Backend]
    API --> DB[(MongoDB)]
    API --> NLP[spaCy NLP Pipeline]
    API --> OAUTH[Google OAuth via Authlib]
```

### Request Lifecycle (Thread Processing)
```mermaid
sequenceDiagram
    participant UI as Frontend
    participant API as FastAPI
    participant DB as MongoDB
    participant NLP as NLP Services

    UI->>API: POST /emails/threads/{thread_id}/process?user_id=...
    API->>DB: find thread by thread_id
    DB-->>API: thread + messages
    API->>NLP: process_thread(messages)
    NLP-->>API: tasks + decisions + questions + meeting details
    API->>DB: insert tasks collection
    API->>DB: update thread(processed flags + insights)
    API-->>UI: processing result
```

### Authentication Flow (Email/Password)
```mermaid
sequenceDiagram
    participant FE as Frontend
    participant API as Auth Router
    participant DB as MongoDB

    FE->>API: POST /auth/register or /auth/login
    API->>DB: create/find user
    API->>API: hash/verify password
    API->>API: create JWT
    API-->>FE: access_token + user profile
    FE->>FE: persist user in localStorage
```

### Google OAuth Flow
```mermaid
sequenceDiagram
    participant FE as Frontend
    participant API as FastAPI OAuth Router
    participant G as Google OAuth
    participant DB as MongoDB

    FE->>API: GET /auth/google
    API->>G: authorize_redirect
    G-->>API: callback with auth response
    API->>G: exchange auth code for token
    API->>DB: upsert user + store gmail_token
    API->>API: create internal JWT
    API-->>FE: redirect /auth/callback?token=...
```

### Backend Module Interaction
```mermaid
flowchart TD
    MAIN[app/main.py] --> AUTH[api/auth.py]
    MAIN --> GOOG[api/google_auth.py]
    MAIN --> EMAILS[api/emails.py]
    MAIN --> TASKS[api/tasks.py]
    MAIN --> SEARCH[api/search.py]

    EMAILS --> PROC[services/email_processor.py]
    PROC --> TE[ml/task_extractor.py]
    PROC --> KE[ml/knowledge_extractor.py]
    PROC --> DB[(MongoDB)]

    AUTH --> SEC[core/security.py]
    AUTH --> DB
    GOOG --> SEC
    GOOG --> DB
    TASKS --> DB
    SEARCH --> DB
```

### AI/NLP Pipeline (Current)
```mermaid
flowchart LR
    TXT[Combined Email Bodies]
    TXT --> TE[TaskExtractor]
    TXT --> KE[KnowledgeExtractor]

    TE --> TSK[description, owner, deadline, priority]
    KE --> KNO[decisions, questions, meeting details]

    TSK --> DB[(tasks collection)]
    KNO --> TH[(threads collection update)]
```

### Database Interaction Model
```mermaid
erDiagram
    USERS ||--o{ THREADS : owns
    USERS ||--o{ TASKS : owns
    THREADS ||--o{ TASKS : generates

    USERS {
      string _id
      string email
      string name
      string password
      string google_id
      object gmail_token
      datetime created_at
    }

    THREADS {
      string _id
      string thread_id
      string user_id
      array messages
      string priority
      string summary
      array decisions
      array questions
      boolean is_meeting
      object meeting_details
      array task_ids
      boolean processed
      datetime created_at
      datetime processed_at
    }

    TASKS {
      string _id
      string thread_id
      string user_id
      string description
      string owner
      string deadline
      string priority
      string status
      datetime created_at
    }
```

---

## 5. Technology Stack

| Category | Technology | Why It Is Used Here |
|---|---|---|
| Frontend | React 19 + TypeScript | Component-based UI with static typing for page and API contracts. |
| Frontend Data | TanStack React Query | Caching, async state, and mutation invalidation around API calls. |
| Frontend Routing | React Router | Multi-page flow for dashboard, thread view, search, auth callback. |
| Frontend UI | Tailwind CSS + lucide-react | Utility-first styling and lightweight icon set. |
| Backend | FastAPI | Async Python API framework with automatic OpenAPI docs. |
| Backend Server | Uvicorn | ASGI runtime for local/dev and production-style serving. |
| Database Driver | Motor (Async Mongo) | Non-blocking MongoDB operations in FastAPI routes. |
| Database | MongoDB | Flexible document model for users, threads, and NLP outputs. |
| AI/NLP | spaCy (`en_core_web_lg`) | NER and sentence parsing for extraction pipelines. |
| AI/NLP (present module) | Hugging Face Transformers | Summarization and zero-shot classifier modules exist in codebase. |
| Authentication | JWT (`python-jose`) + Passlib + Authlib | Token auth, password hashing, and Google OAuth integration. |
| Config | pydantic-settings + dotenv | Environment-based runtime configuration. |
| Testing | React Testing Library + Jest (frontend scaffold) | Baseline UI testing setup from CRA template. |
| DevOps | Docker Compose file | **Partially Implemented:** file exists but currently empty. |
| CI/CD | GitHub Actions | **Partially Implemented:** no workflows present in repository. |

---

## 6. Project Structure

### Root
- `backend/`: FastAPI service, API routes, NLP modules, and data models.
- `frontend/`: React TypeScript client application.
- `ml_pipeline/`: Reserved directory; currently empty.
- `docker-compose.yml`: Present but empty (placeholder for orchestration).

### Backend modules
- `app/main.py`: FastAPI app bootstrap, middleware setup, router registration, lifecycle hooks.
- `app/core/config.py`: Central environment variable mapping.
- `app/core/database.py`: Mongo client connect/close helpers and DB accessor.
- `app/core/security.py`: Password hashing and JWT create/decode logic.
- `app/api/`: Route handlers for auth, OAuth, emails, tasks, and search.
- `app/services/email_processor.py`: Orchestrates NLP extraction and writes results to MongoDB.
- `app/ml/task_extractor.py`: Sentence/action-based task extraction.
- `app/ml/knowledge_extractor.py`: Decision/question/meeting extraction.
- `app/ml/summarizer.py`: BART summarizer module (not yet integrated into API flow).
- `app/ml/priority_classifier.py`: Zero-shot classifier module (not yet integrated into API flow).
- `app/models/`: Pydantic data contracts for user/thread/task payloads.
- `tests/`: Exists but currently empty.

### Frontend modules
- `src/App.tsx`: App shell, route wiring, and authenticated layout behavior.
- `src/context/AuthContext.tsx`: Login/register state management and token persistence.
- `src/services/api.ts`: Axios client + typed endpoint wrappers.
- `src/pages/`: UI routes for login, callback, dashboard, thread view, search, tasks, demo seeding.
- `src/services/types.ts`: Shared frontend TypeScript interfaces for API entities.

---

## 7. Installation

## Prerequisites
- Python 3.10+ (recommended for FastAPI + modern packages)
- Node.js 18+ and npm
- MongoDB running locally (default connection is `mongodb://localhost:27017/mailmind`)
- Optional: Redis (configured, but not actively used in current flow)

## Clone the repository
```bash
git clone <your-repo-url>
cd mail-analytics
```

## Backend setup
```bash
cd backend
python -m venv .venv
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m spacy download en_core_web_lg
```

## Frontend setup
```bash
cd ../frontend
npm install
```

## AI model setup
- spaCy model `en_core_web_lg` is required for current extraction logic.
- Hugging Face models used by optional modules are downloaded at runtime when those modules are instantiated:
  - `facebook/bart-large-cnn`
  - `facebook/bart-large-mnli`

## Environment variables
1. Create or update `backend/.env`.
2. Use placeholders and never commit real secrets.

## Docker setup
- **Partially Implemented:** `docker-compose.yml` exists but is empty in the current repository state.

---

## 8. Environment Variables

| Variable | Purpose | Required | Example value |
|---|---|---|---|
| `MONGODB_URL` | MongoDB connection string used by Motor client | Yes | `mongodb://localhost:27017/mailmind` |
| `SECRET_KEY` | JWT signing key and session middleware secret | Yes | `replace-with-long-random-secret` |
| `GMAIL_CLIENT_ID` | Google OAuth client ID for `/auth/google` | Required for Google OAuth | `1234567890-abcdef.apps.googleusercontent.com` |
| `GMAIL_CLIENT_SECRET` | Google OAuth client secret | Required for Google OAuth | `replace-with-google-client-secret` |
| `REDIS_URL` | Redis URL (future/background processing use) | No (current core flow) | `redis://localhost:6379` |

Security note: Rotate any credentials that were previously committed or shared.

---

## 9. Running the Project

## Backend (development)
```bash
cd backend
# activate virtual environment first
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

## Frontend (development)
```bash
cd frontend
npm start
```

Expected local URLs:
- Frontend: `http://localhost:3000` (default CRA port)
- Backend API: `http://127.0.0.1:8000`
- Swagger UI: `http://127.0.0.1:8000/docs`

## Production mode (current state)
- Backend can be served without reload:
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```
- Frontend can be built with:
```bash
npm run build
```
- **Partially Implemented:** No repository-provided production deployment pipeline, reverse proxy config, or container orchestration config.

## Docker Compose
- **Partially Implemented:** Compose file is empty; there is no runnable Compose stack yet.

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
- No caching layer (Redis dependency exists but is not wired into request path).
- No background task queue currently used (Celery dependency present, workers package empty).
- No load/perf test suite in repository.

---

## 15. CI/CD

**Partially Implemented**

Current repository state:
- No `.github/workflows` pipeline definitions.
- No deployment manifests or release automation files.
- `docker-compose.yml` exists but is empty.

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
- Backend test directory exists but is empty.

### Practical coverage level
- **Partially Implemented:** No project-specific backend API tests.
- **Partially Implemented:** Frontend test appears scaffold/default and not aligned with current UI behavior.

### Commands
```bash
# Frontend tests
cd frontend
npm test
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
| Docker Compose runtime | Partially Implemented |
| CI/CD automation | Partially Implemented |
| Automated test suite | Partially Implemented |

---

## Recruiter and Interviewer Notes

This repository demonstrates:
- End-to-end full-stack integration (React + FastAPI + MongoDB).
- Practical NLP feature engineering with deterministic extraction logic.
- Authentication architecture combining JWT and third-party OAuth.
- Clear extension points where production hardening is still required.

It is best described as a strong functional prototype with production-oriented architecture, plus clearly identifiable hardening tasks for deployment-grade readiness.
