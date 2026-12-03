# GAME-STORY-002: Resume a game by URL

**Priority:** Supporting
**Architecture references:**
- [§5.2 API Layer — GET /games/{id}](../architecture/05-building-block-view.md)
- [§5.3 Game Session](../architecture/05-building-block-view.md)
- [§5.6 Persistence](../architecture/05-building-block-view.md)
- [§4.4 API Design](../architecture/04-solution-strategy.md)
- [ADR-002 Modular Monolith](../architecture/09-architecture-decisions.md)
- [ADR-005 Domain Model Never Exposed Directly](../architecture/09-architecture-decisions.md)
- [ADR-007 Board Persisted as JSON per Game Row](../architecture/09-architecture-decisions.md)

---

## Original Story

AS A player
I WANT to open a game by URL (e.g. `/game/abc-123`)
SO THAT I see the same board and status I left and can continue playing without restarting

### SCENARIO 1: Valid game URL loads and displays the game state

**Scenario ID:** GAME-STORY-002-S1

**GIVEN**
* a game exists with `id = "abc-123"` and `status = "new"` or `"in_progress"`
* the browser URL is `/game/abc-123`

**WHEN**
* the frontend calls `GET /games/abc-123`

**THEN**
* the backend returns HTTP 200
* the response body contains `id: "abc-123"`, `difficulty`, `status`, and `board`
* cells in the board contain only position and state for unrevealed cells (no `has_mine` or `adjacent`, §8.3, ADR-005)
* the frontend renders the board with the correct dimensions and cell states

### SCENARIO 2: Unknown game ID shows "Game not found" with "New game" button

**Scenario ID:** GAME-STORY-002-S2

**GIVEN**
* no game exists with `id = "nonexistent-id"`
* the browser URL is `/game/nonexistent-id`

**WHEN**
* the frontend calls `GET /games/nonexistent-id`

**THEN**
* the backend returns HTTP 404 with `{"detail": "Game not found"}`
* the frontend renders a "Game not found" message
* a "New game" button is visible that navigates to the difficulty selector

---

## INFRA Sub-Stories

### GAME-INFRA-002.1: Deployment — no new Docker or pytest changes required

**Parent:** GAME-STORY-002
**Architecture references:**
- [GAME-INFRA-001.1](./game-creation.md)
- [GAME-INFRA-001.2](./game-creation.md)
- [§7.2 Runtime Environment](../architecture/07-deployment-view.md)

**Description:** The Dockerfile, `requirements.txt`, `src/`/`tests/` layout, and `PYTHONPATH` were fully established in GAME-INFRA-001.1 and GAME-INFRA-001.2. Tests for the `GET /games/{id}` endpoint run inside the same `kata-tests` image with no Dockerfile or project-structure changes.

#### SCENARIO 1: GET /games/{id} tests run inside the existing kata-tests image

**Scenario ID:** GAME-INFRA-002.1-S1

**GIVEN**
* the `kata-tests` image was built as defined in GAME-INFRA-001.1
* test files for `GET /games/{id}` exist under `tests/`

**WHEN**
* `docker run --rm kata-tests` is executed

**THEN**
* pytest discovers and runs the `GET /games/{id}` tests without any image rebuild or Dockerfile change
* the suite exits with code 0

---

### GAME-INFRA-002.2: Data store — existing games table supports load by id

**Parent:** GAME-STORY-002
**Architecture references:**
- [§5.6 Persistence](../architecture/05-building-block-view.md)
- [§8.4 Domain Model & Serialization](../architecture/08-cross-cutting-concepts.md)
- [ADR-007 Board Persisted as JSON per Game Row](../architecture/09-architecture-decisions.md)
- [GAME-INFRA-001.3](./game-creation.md)

**Description:** The existing `games` table schema (from GAME-INFRA-001.3) supports loading a game by `id`. `Persistence.load(id)` returns a fully populated `GameState` including the board JSON. No schema changes are needed.

#### SCENARIO 1: load() returns a game row with full board JSON

**Scenario ID:** GAME-INFRA-002.2-S1

**GIVEN**
* a game row exists in `games` with `id = "abc-123"`, `difficulty = "Beginner"`, `status = "in_progress"`
* the `board` column contains valid JSON with a 9×9 board and 10 revealed cells

**WHEN**
* `Persistence.load("abc-123")` is called

**THEN**
* the returned `GameState` has `id = "abc-123"`, `difficulty = "Beginner"`, `status = "in_progress"`
* `board.rows = 9`, `board.cols = 9`
* the `board.cells` list contains exactly 81 cells with correct `state` values

#### SCENARIO 2: load() returns None for unknown id

**Scenario ID:** GAME-INFRA-002.2-S2

**GIVEN**
* no row exists in `games` with `id = "unknown"`

**WHEN**
* `Persistence.load("unknown")` is called

**THEN**
* the return value is `None`
* no exception is raised

---

### GAME-INFRA-002.3: No event infrastructure required (synchronous REST)

**Parent:** GAME-STORY-002
**Architecture references:**
- [ADR-002 Modular Monolith](../architecture/09-architecture-decisions.md)
- [§6.2 Game Initialization Flow](../architecture/06-runtime-view.md)

**Description:** The architecture is a synchronous modular monolith with no message bus (ADR-002). `GET /games/{id}` is a direct in-process call from API Layer → Game Session → Persistence. No queue, topic, or event infrastructure exists or is needed.

#### SCENARIO 1: GET /games/{id} completes synchronously within the request

**Scenario ID:** GAME-INFRA-002.3-S1

**GIVEN**
* the backend receives `GET /games/{id}`

**WHEN**
* the request is processed

**THEN**
* the response is returned in the same HTTP transaction
* no outbound message is published to any queue or topic
* the game row is readable in SQLite before the HTTP response reaches the client

---

### GAME-INFRA-002.4: Monitoring — GET /games/{id} logged with game_id

**Parent:** GAME-STORY-002
**Architecture references:**
- [§8.6 Logging](../architecture/08-cross-cutting-concepts.md)
- [§10.2 Quality Scenarios](../architecture/10-quality-requirements.md)
- [GAME-INFRA-001.5](./game-creation.md)
- [REVEAL-INFRA-001.4](./cell-reveal.md)

**Description:** The structured logging middleware established in GAME-INFRA-001.5 and extended in REVEAL-INFRA-001.4 already captures `game_id` on all endpoints. `GET /games/{id}` requests are logged with `method=GET`, `path=/games/{id}`, `status`, `duration`, and `game_id`.

#### SCENARIO 1: Successful GET /games/{id} produces a structured log line

**Scenario ID:** GAME-INFRA-002.4-S1

**GIVEN**
* the backend is running with logging enabled
* a game exists with `id = "game-xyz"`

**WHEN**
* `GET /games/game-xyz` is called and returns HTTP 200

**THEN**
* stdout contains exactly one log line for this request
* the line includes `method=GET`, `path=/games/game-xyz`, `status=200`, a `duration` in milliseconds, and `game_id=game-xyz`

---

## BE Sub-Stories

### GAME-BE-002.1: GET /games/{id} endpoint — return game state or 404

**Parent:** GAME-STORY-002
**Architecture references:**
- [§5.2 API Layer](../architecture/05-building-block-view.md)
- [§4.4 API Design](../architecture/04-solution-strategy.md)
- [ADR-005 Domain Model Never Exposed Directly](../architecture/09-architecture-decisions.md)
- [ADR-008 Error Mapping in API Layer](../architecture/09-architecture-decisions.md)

**Description:** The `GET /games/{id}` FastAPI router calls `Game Session.get_game(id)`, maps the returned `GameState` to a response DTO (same structure as POST /games response, ADR-005), and maps `GameNotFound` to HTTP 404.

#### SCENARIO 1: Valid id returns 200 with game state DTO

**Scenario ID:** GAME-BE-002.1-S1

**GIVEN**
* a game exists with `id = "g1"` and `status = "in_progress"`
* the router for `GET /games/{id}` is registered

**WHEN**
* `GET /games/g1` is called

**THEN**
* the router calls `Game Session.get_game("g1")`
* the response status is 200
* the response body contains `id: "g1"`, `difficulty`, `status: "in_progress"`, `board.rows`, `board.cols`
* cells in the response contain only position and state for unrevealed cells (no `has_mine` or `adjacent` for hidden cells, §8.3, ADR-005)

#### SCENARIO 2: Unknown id returns 404 with error DTO

**Scenario ID:** GAME-BE-002.1-S2

**GIVEN**
* no game exists with `id = "unknown"`

**WHEN**
* `GET /games/unknown` is called

**THEN**
* the router returns HTTP 404
* the response body matches `{"detail": "Game not found"}`

---

### GAME-BE-002.2: Game Session — get_game() loads and returns game state

**Parent:** GAME-STORY-002
**Architecture references:**
- [§5.3 Game Session](../architecture/05-building-block-view.md)
- [§5.6 Persistence](../architecture/05-building-block-view.md)

**Description:** `Game Session.get_game(id)` calls `Persistence.load(id)` and returns the `GameState` without modification.

#### SCENARIO 1: get_game() returns full GameState for existing id

**Scenario ID:** GAME-BE-002.2-S1

**GIVEN**
* `Persistence.load("g1")` returns a `GameState` with `status = "in_progress"`

**WHEN**
* `Game Session.get_game("g1")` is called

**THEN**
* the returned `GameState` is identical to the one returned by Persistence.load

#### SCENARIO 2: get_game() raises GameNotFound for unknown id

**Scenario ID:** GAME-BE-002.2-S2

**GIVEN**
* `Persistence.load("unknown")` returns `None`

**WHEN**
* `Game Session.get_game("unknown")` is called

**THEN**
* `GameNotFound` exception is raised
* no HTTP response is returned (handled by API Layer mapping)

---

## FE Sub-Stories

### GAME-FE-002.1: Game page loads from URL and renders board

**Parent:** GAME-STORY-002
**Architecture references:**
- [§5.2 API Layer — GET /games/{id}](../architecture/05-building-block-view.md)
- [§8.3 Game State Exposure](../architecture/08-cross-cutting-concepts.md)
- [ADR-005 Domain Model Never Exposed Directly](../architecture/09-architecture-decisions.md)

**Description:** A `GamePage` component reads the `id` from the URL (e.g. `/game/abc-123`), calls `GET /games/{id}`, and renders the `Board` component with the returned game state.

#### SCENARIO 1: Valid URL loads game and renders board

**Scenario ID:** GAME-FE-002.1-S1

**GIVEN**
* the browser URL is `/game/game-123`
* the backend returns `GET /games/game-123` with a 9×9 board in `status = "in_progress"`

**WHEN**
* the `GamePage` component mounts

**THEN**
* the `Board` component receives the game state and renders a 9×9 grid
* the cell states in the DOM match the `state` values in the response
* no difficulty selector is visible

#### SCENARIO 2: Unknown URL shows "Game not found" with "New game" button

**Scenario ID:** GAME-FE-002.1-S2

**GIVEN**
* the browser URL is `/game/unknown-id`
* the backend returns HTTP 404 with `{"detail": "Game not found"}`

**WHEN**
* the `GamePage` component mounts

**THEN**
* a "Game not found" message is visible in the DOM
* a "New game" button is rendered
* clicking the button navigates to the difficulty selector

---

### GAME-FE-002.2: Board rendering respects existing cell states

**Parent:** GAME-STORY-002
**Architecture references:**
- [§8.3 Game State Exposure](../architecture/08-cross-cutting-concepts.md)
- [ADR-005 Domain Model Never Exposed Directly](../architecture/09-architecture-decisions.md)

**Description:** The `Board` component reuses the same rendering logic as after a reveal or flag action. Revealed cells show numbers or blank; flagged cells show a flag icon; hidden cells are clickable.

#### SCENARIO 1: Board renders all cell states correctly

**Scenario ID:** GAME-FE-002.2-S1

**GIVEN**
* the game state contains 5 revealed cells, 2 flagged cells, and 74 hidden cells

**WHEN**
* the `Board` component renders

**THEN**
* exactly 5 cells display their `adjacent` count or blank
* exactly 2 cells display a flag icon
* exactly 74 cells are rendered in a clickable hidden state

---

## Implementation Order

1. **GAME-INFRA-002.1** — Confirm no new deployment changes (references GAME-INFRA-001.1)
2. **GAME-INFRA-002.2** — Verify Persistence.load() works correctly
3. **GAME-INFRA-002.3** — Confirm synchronous flow, no event infrastructure
4. **GAME-INFRA-002.4** — Confirm logging captures `GET /games/{id}` with `game_id`
5. **GAME-BE-002.2** — `Game Session.get_game()` (depends on Persistence.load)
6. **GAME-BE-002.1** — `GET /games/{id}` router + error mapping (depends on BE-002.2)
7. **GAME-FE-002.1** — `GamePage` component and URL routing (depends on BE-002.1)
8. **GAME-FE-002.2** — `Board` re-render with existing states
9. **GAME-STORY-002 E2E** — Full flow: navigate to `/game/{id}` → `GET /games/{id}` → board renders
