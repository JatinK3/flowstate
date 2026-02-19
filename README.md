# FlowState: Deterministic Task Management Engine

## 1. Overview
**FlowState** is a deterministic workflow engine designed to enforce strict task state transitions. Unlike generic task managers that allow arbitrary edits, FlowState implements a rigid state machine that guarantees data integrity and process adherence. It ensures that tasks follow a predictable lifecycle: `Draft -> Active -> Completed -> Archived`.

## 2. Architecture
The system is built on a robust Flask API with a clear separation of concerns, avoiding generic status updates in favor of explicit, logic-driven transitions.

-   **Flask API**: Serves as the interface for the frontend application.
-   **Service-Layer Enforcement**: Business logic is decoupled from the database model, ensuring that all changes pass through a validation layer before persistence.
-   **Enum-Based State Machine**: `TaskStatus` enum defines the only valid states, preventing invalid string values from ever entering the system.
-   **Explicit Transition Endpoints**: The API uses specific logic to handle transitions (e.g., locking edits when archiving), rather than a simple CRUD `update` that blindly accepts changes.

### Architectural Decisions
-   **Avoided Generic Status Updates**: To prevent users (or API clients) from skipping steps or reverting tasks illegally (e.g., moving from `Archived` back to `Draft`).
-   **Avoided Implicit State Mutation**: Side effects (like setting `completed_at` timestamps) are handled explicitly during the state transition, not as a side effect of a database trigger.

## 3. Business Rules
The core value of FlowState is its strict adherence to business rules:

1.  **Sequential Progression**: Tasks must move strictly from `Draft` -> `Active` -> `Completed` -> `Archived`.
2.  **Immutability of History**: Once a task is `Archived`, it becomes **immutable**. No properties (title, description, status) can be changed.
3.  **Active Task Protection**: Tasks in the `Active` state cannot be deleted. They must be completed or archived first to preserve the audit trail of work in progress.
4.  **Unique Constraints**: Task titles must be unique to prevent duplicates and confusion.

## 4. Safety Mechanisms
To maximize reliability and data integrity, strict safety mechanisms are implemented at multiple levels:

-   **Database Constraints**: SQL-level unique constraints on `title` and strict types for `status` ensure data consistency even if application logic fails.
-   **Enum Enforcement**: Pydantic schemas and SQLAlchemy models strictly type-check `TaskStatus` inputs.
-   **Service-Layer Guardrails**: The route handlers explicitly check for valid transitions before attempting any database operation, returning `400 Bad Request` for illegal moves.
-   **Field-Level Guards**: Routes manually reject specific sensitive fields (like `status` in updates) to act as a second line of defense behind the schema validation.
-   **Validation Schemas**: Pydantic `Payload` models sanitize and validate all incoming requests, stripping unknown fields and ensuring required data is present.

## 5. Testing Strategy
Our testing strategy focuses on behavioral correctness and state integrity:

-   **Transition Tests**: specific tests verify that valid transitions (e.g., `Draft` -> `Active`) succeed and trigger correct side effects.
-   **Invalid State Tests**: Extensive negative testing ensures that illegal transitions (e.g., `Draft` -> `Completed`) are blocked.
-   **CRUD & Validation Tests**: Comprehensive coverage for Create, Read, Update, Delete operations, including strict input validation (missing fields, invalid types) and 404 error handling.
-   **Granular State Logic**: Verifies property-based invariants like `completed_at` timestamps and ensures transition idempotency (e.g., verifying you cannot complete a task twice).
-   **Immutable Archive Tests**: Verification that `Archived` tasks are strictly read-only.

## 6. Observability
-   **Structured Errors**: The API returns consistent JSON error responses (`{ status: 'error', message: '...' }`), allowing clients to handle failures gracefully.
-   **logging**: Critical state changes and validation failures are logged using structured logging, allowing failures to be diagnosable in production.

## 7. AI Usage
This project leverages AI for efficiency while maintaining engineering rigor:

-   **Scaffolding & UI**: Generative AI was used to rapidly scaffold the React frontend and CSS grid layouts.
-   **Manual Business Logic**: The core backend logic, state machine enforcement, and safety mechanisms were written and reviewed manually to ensure exact compliance with business rules.
-   **Verification via Tests**: All AI-assisted code was verified against a rigorous unit test suite. No code was accepted without passing verification.
-   **No Proprietary Prompts**: The implementation uses standard engineering prompts, ensuring no IP leakage or dependency on specific prompt libraries.

## 8. Tradeoffs
In the interest of transparency and focusing on the core deterministic engine, the following tradeoffs were made:

-   **No Authentication**: The system is currently single-tenant. Adding Auth0 or JWT would be the next logical step.
-   **No Pagination**: The `GET /tasks` endpoint returns all records. For production with thousands of tasks, server-side pagination (limit/offset) is required.
-   **No Audit Log Table**: While state changes are restricted, a separate `audit_logs` table to track *who* made changes and *when* would enhance accountability.
-   **Minimal UI**: The frontend is a functional Single Page Application (SPA) designed to demonstrate the engine's capabilities, not a fully featured product suite.

## 9. Setup & Running

# Prerequisites
- Python 3.8+
- Node.js 16+
- PostgreSQL

### 1. Backend Setup
#### Using `uv` (Recommended)
```bash
uv sync
source .venv/bin/activate
```
Run from the repo root (where `pyproject.toml` and `uv.lock` live).

#### Using Standard pip
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```
**Environment Variables (.env)**:
Create a `.env` file in the root:
```env
POSTGRES_DB_URI=postgresql://user:password@localhost:5432/task_db
```
**Run Server**:
```bash
cd backend
python3 main.py
```

### 2. Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

### 3. Running Tests
```bash
python3 -m unittest backend/tests/test_tasks.py
```
OR
```bash
python3 -m unittest -v backend/tests/test_tasks.py
```

## Walkthrough Video

A 16-minute walkthrough explaining architecture, business rules, verification strategy, invariants:

[[Walkthrough Video Link](https://drive.google.com/file/d/1RjwFn8UwFXmqYPABr5ICtiKXIeqCNMe1/view?usp=drive_link)]