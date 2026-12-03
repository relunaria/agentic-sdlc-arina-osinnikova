# GAME-STORY-004: See a clear error message when the backend is unavailable or returns 404/409/422

**Priority:** Supporting
**Architecture references:**
- [§1.1 Requirements Overview — error messages](../architecture/01-introduction-and-goals.md)
- [§5.2 API Layer — error mapping](../architecture/05-building-block-view.md)
- [§8.5 Error Handling](../architecture/08-cross-cutting-concepts.md)
- [ADR-008 Error Mapping in API Layer](../architecture/09-architecture-decisions.md)

---

## Original Story

AS A player
I WANT to see a clear error message when the backend is unavailable or returns an error
SO THAT I understand what went wrong and can take corrective action

### SCENARIO 1: Network error or 5xx shows "Server unavailable, try again"

**Scenario ID:** GAME-STORY-004-S1

**GIVEN**
* the backend is unreachable (network error or 5xx response)

**WHEN**
* the frontend calls any backend endpoint

**THEN**
* the frontend displays "Server unavailable, try again"
* the board remains visible and usable (no hard error or white screen)

### SCENARIO 2: 404 Game not found shows backend detail message

**Scenario ID:** GAME-STORY-004-S2

**GIVEN**
* the backend returns HTTP 404 with `{"detail": "Game not found"}`

**WHEN**
* the frontend receives the response

**THEN**
* the frontend displays "Game not found" (extracted from `detail` field)
* the board remains usable or shows a "New game" option

### SCENARIO 3: 409 Game finished shows backend detail message

**Scenario ID:** GAME-STORY-004-S3

**GIVEN**
* the backend returns HTTP 409 with `{"detail": "Game already finished"}`

**WHEN**
* the frontend receives the response

**THEN**
* the frontend displays "Game already finished" (extracted from `detail` field)
* the board remains non-interactive (as expected for finished game)

### SCENARIO 4: 422 Invalid coordinates shows backend detail message

**Scenario ID:** GAME-STORY-004-S4

**GIVEN**
* the backend returns HTTP 422 with `{"detail": "Invalid coordinates"}`

**WHEN**
* the frontend receives the response

**THEN**
* the frontend displays "Invalid coordinates" (extracted from `detail` field)
* the board remains usable for valid moves

---

## INFRA Sub-Stories

### GAME-INFRA-004.1: Deployment — no new Docker or pytest changes required

**Parent:** GAME-STORY-004
**Architecture references:**
- [GAME-INFRA-001.1](./game-creation.md)
- [GAME-INFRA-001.2](./game-creation.md)
- [REVEAL-INFRA-001.1](./cell-reveal.md)
- [FLAG-INFRA-001.1](./flag-toggle.md)
- [§7.2 Runtime Environment](../architecture/07-deployment-view.md)

**Description:** The Dockerfile, `requirements.txt`, `src/`/`tests/` layout, and `PYTHONPATH` were fully established in GAME-INFRA-001.1 and GAME-INFRA-001.2. This story adds no backend changes; frontend-only tests run inside the same `kata-tests` image.

#### SCENARIO 1: Error-message tests run inside the existing kata-tests image

**Scenario ID:** GAME-INFRA-004.1-S1

**GIVEN**
* the `kata-tests` image was built as defined in GAME-INFRA-001.1
* test files for error handling exist under `tests/` (frontend tests)

**WHEN**
* `docker run --rm kata-tests` is executed

**THEN**
* pytest discovers and runs the error-handling tests without any image rebuild or Dockerfile change
* the suite exits with code 0

---

### GAME-INFRA-004.2: No event infrastructure required (synchronous REST)

**Parent:** GAME-STORY-004
**Architecture references:**
- [ADR-002 Modular Monolith](../architecture/09-architecture-decisions.md)

**Description:** Error handling is part of the synchronous REST flow. No event infrastructure is introduced. Errors are returned in the HTTP response.

#### SCENARIO 1: Error messages are part of existing synchronous responses

**Scenario ID:** GAME-INFRA-004.2-S1

**GIVEN**
* the backend returns a 4xx or 5xx response

**WHEN**
* the frontend receives the response

**THEN**
* the error is returned in the same HTTP transaction
* no outbound message is published to any queue or topic

---

### GAME-INFRA-004.3: No data store changes required

**Parent:** GAME-STORY-004
**Architecture references:**
- [GAME-INFRA-001.3](./game-creation.md)

**Description:** Error messages are displayed client-side based on HTTP status and response body. No database changes are needed.

---

### GAME-INFRA-004.4: Monitoring — no additional logging required

**Parent:** GAME-STORY-004
**Architecture references:**
- [GAME-INFRA-001.5](./game-creation.md)

**Description:** The existing logging infrastructure (GAME-INFRA-001.5) already logs all HTTP responses with their status codes. No additional logging is needed for error handling.

---

## BE Sub-Stories

### GAME-BE-004.1: No backend changes required

**Parent:** GAME-STORY-004
**Architecture references:**
- [§8.5 Error Handling](../architecture/08-cross-cutting-concepts.md)
- [ADR-008 Error Mapping in API Layer](../architecture/09-architecture-decisions.md)

**Description:** The backend already returns structured error messages in the format `{"detail": "<message>"}` (ADR-008). The frontend extracts the `detail` field for display. No backend changes are required.

#### SCENARIO 1: 404 error includes detail message in response body

**Scenario ID:** GAME-BE-004.1-S1

**GIVEN**
* the backend returns HTTP 404 for an unknown game

**WHEN**
* the frontend receives the response

**THEN**
* the response body is `{"detail": "Game not found"}` or equivalent
* no additional fields are needed for frontend display

---

## FE Sub-Stories

### GAME-FE-004.1: Error handling component displays appropriate messages

**Parent:** GAME-STORY-004
**Architecture references:**
- [§1.1 Requirements Overview — error messages](../architecture/01-introduction-and-goals.md)
- [§8.5 Error Handling](../architecture/08-cross-cutting-concepts.md)
- [ADR-008 Error Mapping in API Layer](../architecture/09-architecture-decisions.md)

**Description:** An `ErrorBanner` component displays error messages based on HTTP status code. Network errors and 5xx show "Server unavailable, try again"; 404/409/422 show the extracted `detail` message from the response body.

#### SCENARIO 1: Network error shows "Server unavailable, try again"

**Scenario ID:** GAME-FE-004.1-S1

**GIVEN**
* the backend is unreachable (network error)

**WHEN**
* the frontend receives the error

**THEN**
* the `ErrorBanner` component displays "Server unavailable, try again"
* the board remains visible and usable (e.g., flags remain visible)

#### SCENARIO 2: 404 Game not found shows detail message

**Scenario ID:** GAME-FE-004.1-S2

**GIVEN**
* the backend returns HTTP 404 with `{"detail": "Game not found"}`

**WHEN**
* the frontend receives the response

**THEN**
* the `ErrorBanner` component displays "Game not found"
* the board is replaced with a "New game" option or the error message alone

#### SCENARIO 3: 409 Game finished shows detail message

**Scenario ID:** GAME-FE-004.1-S3

**GIVEN**
* the backend returns HTTP 409 with `{"detail": "Game already finished"}`

**WHEN**
* the frontend receives the response

**THEN**
* the `ErrorBanner` component displays "Game already finished"
* the board remains non-interactive (as expected)

#### SCENARIO 4: 422 Invalid coordinates shows detail message

**Scenario ID:** GAME-FE-004.1-S4

**GIVEN**
* the backend returns HTTP 422 with `{"detail": "Invalid coordinates"}`

**WHEN**
* the frontend receives the response

**THEN**
* the `ErrorBanner` component displays "Invalid coordinates"
* the board remains usable for valid moves

---

## Implementation Order

1. **GAME-INFRA-004.1** — Confirm no new deployment changes (references GAME-INFRA-001.1)
2. **GAME-INFRA-004.2** — Confirm error handling uses existing synchronous flow
3. **GAME-INFRA-004.3** — Confirm no database changes
4. **GAME-INFRA-004.4** — Confirm no additional logging needed
5. **GAME-BE-004.1** — Confirm no backend changes required (existing error format)
6. **GAME-FE-004.1** — `ErrorBanner` component implementation
7. **GAME-STORY-004 E2E** — Full flow: error occurs → banner shows clear message → board remains usable
