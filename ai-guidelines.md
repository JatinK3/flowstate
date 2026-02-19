# AI Usage & Guidance

## Purpose
AI tools were used to assist with scaffolding, boilerplate generation, and frontend UI setup. All business rules and domain logic were manually designed and reviewed.

## Constraints Given to AI
-   **AI must not modify business rules.**
-   **AI must not introduce direct status mutation.**
-   **All state transitions must remain in the service layer.**
-   **AI-generated database changes must preserve invariants.**
-   **No implicit state transitions allowed.**
-   **No silent exception handling.**
-   **No raw SQL in routes.**
-   **Use Modern SQLAlchemy 2.0 Syntax (e.g., `db.session.get` over `query.get`).**

## Verification Process
-   **All AI-generated code was reviewed manually.**
-   **All transition logic verified against business rules.**
-   **Tests were written to validate correctness.**
-   **No AI output was merged without review.**

## Risk Mitigation
### AI can introduce:
-   Hidden state mutations
-   Inconsistent naming
-   Unnecessary complexity

### To prevent this:
-   **Service layer was locked as the single source of truth.**
-   **Transition rules centralized.**
-   **Tests written before finalizing logic.**
