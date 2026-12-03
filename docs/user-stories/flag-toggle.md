# FLAG-STORY-001: Toggle a flag on a cell

**Priority:** Supporting
**Architecture references:**
- [§5.2 API Layer — POST /games/{id}/flag](../architecture/05-building-block-view.md)
- [§5.3 Game Session](../architecture/05-building-block-view.md)
- [§5.4 Game Engine](../architecture/05-building-block-view.md)
- [§5.6 Persistence](../architecture/05-building-block-view.md)
- [§6.4 Subsequent Moves Flow](../architecture/06-runtime-view.md)
- [§4.4 API Design](../architecture/04-solution-strategy.md)
- [ADR-002 Modular Monolith](../architecture/09-architecture-decisions.md)
- [ADR-005 Domain Model Never Exposed Directly](../architecture/09-architecture-decisions.md)
- [ADR-006 Pure Functions for Game Logic](../architecture/09-architecture-decisions.md)

---

## Original Story

AS A player
I WANT to right-click a cell to toggle a flag
SO THAT I can mark cells I believe contain mines and prevent accidental reveals

### SCENARIO 1: Right-click toggles flag on an unrevealed cell

**Scenario ID:** FLAG-STORY-001-S1

**GIVEN**
* a game exists with `status = "in_progress"`
* cell (2, 3) has `state = "hidden"`

**WHEN**
* the player right-clicks cell (2, 3)
* the frontend sends `POST /games/{id}/flag` with `{"row": 2, "col": 3}`

**THEN**
* the backend returns HTTP 200
* the response body contains a `board.cells` list where cell (2, 3) has `state: "flagged"`
* the game state is persisted to SQLite

### SCENARIO 2: Flagging a revealed cell returns 422 with error message

**Scenario ID:** FLAG-STORY-001-S2

**GIVEN**
* a game exists with `status = "in_progress"`
* cell (2, 3) has `state = "revealed"`

**WHEN**
* the frontend sends `POST /games/{id}/flag` with `{"row": 2, "col": 3}`

**THEN**
* the backend returns HTTP 422
* the response body matches `{"detail": "Cannot flag a revealed cell"}`
* no state change occurs in the database

### SCENARIO 3: Flagging on a finished game returns 409

**Scenario ID:** FLAG-STORY-001-S3

**GIVEN**
* a game exists with `status = "won"` or `status = "lost"`

**WHEN**
* the frontend sends `POST /games/{id}/flag` with any valid coordinates

**THEN**
* the backend returns HTTP 409
* the response body is `{"detail": "Game already finished"}`
* no state change occurs

---

## INFRA Sub-Stories

### FLAG-INFRA-001.1: Deployment — no new Docker or pytest changes required

**Parent:** FLAG-STORY-001
**Architecture references:**
- [GAME-INFRA-001.1](./game-creation.md)
- [GAME-INFRA-001.2](./game-creation.md)
- [REVEAL-INFRA-001.1](./cell-reveal.md)
- [§7.2 Runtime Environment](../architecture/07-deployment-view.md)

**Description:** The Dockerfile, `requirements.txt`, `src/`/`tests/` layout, and `PYTHONPATH` were fully established in GAME-INFRA-001.1 and GAME-INFRA-001.2. Tests for the flag endpoint run inside the same `kata-tests` image with no Dockerfile or project-structure changes.

#### SCENARIO 1: Flag tests run inside the existing kata-tests image

**Scenario ID:** FLAG-INFRA-001.1-S1

**GIVEN**
* the `kata-tests` image was built as defined in GAME-INFRA-001.1
* test files for the flag endpoint exist under `tests/`

**WHEN**
* `docker run --rm kata-tests` is executed

**THEN**
* pytest discovers and runs the flag-related tests without any image rebuild or Dockerfile change
* the suite exits with code 0

---

### FLAG-INFRA-001.2: Data store — existing games table supports flag updates

**Parent:** FLAG-STORY-001
**Architecture references:**
- [§5.6 Persistence](../architecture/05-building-block-view.md)
- [§8.4 Domain Model & Serialization](../architecture/08-cross-cutting-concepts.md)
- [ADR-007 Board Persisted as JSON per Game Row](../architecture/09-architecture-decisions.md)
- [GAME-INFRA-001.3](./game-creation.md)

**Description:** The existing `games` table schema supports updating a game row with a modified board JSON. `Persistence.save()` overwrites the existing row with the updated `GameState` after a flag toggle. No schema changes are needed.

#### SCENARIO 1: Flag toggle persists updated board state

**Scenario ID:** FLAG-INFRA-001.2-S1

**GIVEN**
* a game row exists with `id = "g1"` and `status = "in_progress"`
* the board JSON contains 81 cells with cell (1, 1) having `state = "hidden"`

**WHEN**
* `POST /games/g1/flag` sets cell (1, 1) to `state = "flagged"`

**THEN**
* the `games` row for `id = "g1"` has `board` JSON with cell (1, 1) having `state = "flagged"`
* `Persistence.load("g1")` returns a `GameState` with the updated board

---

### FLAG-INFRA-001.3: No event infrastructure required (synchronous REST)

**Parent:** FLAG-STORY-001
**Architecture references:**
- [ADR-002 Modular Monolith](../architecture/09-architecture-decisions.md)
- [§6.4 Subsequent Moves Flow](../architecture/06-runtime-view.md)

**Description:** The architecture is a synchronous modular monolith with no message bus (ADR-002). Flag toggle is a direct in-process call (API Layer → Game Session → Game Engine → Persistence). No queue, topic, or event infrastructure exists or is needed.

#### SCENARIO 1: Flag toggle completes synchronously within the HTTP request

**Scenario ID:** FLAG-INFRA-001.3-S1

**GIVEN**
* the backend receives `POST /games/{id}/flag`

**WHEN**
* the request is processed

**THEN**
* the HTTP response is returned in the same transaction
* the game state is persisted before the response reaches the client
* no outbound message is published to any queue or topic

---

### FLAG-INFRA-001.4: Monitoring — flag endpoint logged with game_id

**Parent:** FLAG-STORY-001
**Architecture references:**
- [§8.6 Logging](../architecture/08-cross-cutting-concepts.md)
- [§10.2 Quality Scenarios](../architecture/10-quality-requirements.md)
- [GAME-INFRA-001.5](./game-creation.md)
- [REVEAL-INFRA-001.4](./cell-reveal.md)

**Description:** The structured logging middleware established in GAME-INFRA-001.5 and extended in REVEAL-INFRA-001.4 already captures `game_id` on all endpoints. `POST /games/{id}/flag` requests are logged with `method=POST`, `path=/games/{id}/flag`, `status`, `duration`, and `game_id`.

#### SCENARIO 1: Flag toggle produces a structured log line

**Scenario ID:** FLAG-INFRA-001.4-S1

**GIVEN**
* the backend is running with logging enabled
* a game exists with `id = "game-abc"`

**WHEN**
* `POST /games/game-abc/flag` with `{"row": 0, "col": 0}` returns HTTP 200

**THEN**
* stdout contains exactly one log line for this request
* the line includes `method=POST`, `path=/games/game-abc/flag`, `status=200`, a `duration` in milliseconds, and `game_id=game-abc`

---

## BE Sub-Stories

### FLAG-BE-001.1: POST /games/{id}/flag endpoint — validate input and delegate to Game Session

**Parent:** FLAG-STORY-001
**Architecture references:**
- [§5.2 API Layer](../architecture/05-building-block-view.md)
- [§4.4 API Design](../architecture/04-solution-strategy.md)
- [ADR-005 Domain Model Never Exposed Directly](../architecture/09-architecture-decisions.md)
- [ADR-008 Error Mapping in API Layer](../architecture/09-architecture-decisions.md)

**Description:** The `POST /games/{id}/flag` FastAPI router validates that `row` and `col` are within board bounds, calls `Game Session.toggle_flag(id, row, col)`, maps the returned `GameState` to a response DTO (ADR-005), and maps domain exceptions to 404/409/422 (ADR-008).

#### SCENARIO 1: Valid flag toggle returns 200 with updated DTO

**Scenario ID:** FLAG-BE-001.1-S1

**GIVEN**
* a game exists with `id = "g1"` and `status = "in_progress"`
* cell (1, 1) has `state = "hidden"`

**WHEN**
* `POST /games/g1/flag` is called with `{"row": 1, "col": 1}`

**THEN**
* the router calls `Game Session.toggle_flag("g1", 1, 1)`
* the response status is 200
* the response body contains a `board.cells` list where cell (1, 1) has `state: "flagged"`

#### SCENARIO 2: Flagging a revealed cell returns 422

**Scenario ID:** FLAG-BE-001.1-S2

**GIVEN**
* a game exists with cell (1, 1) having `state = "revealed"`

**WHEN**
* `POST /games/g1/flag` is called with `{"row": 1, "col": 1}`

**THEN**
* the router returns HTTP 422
* the response body matches `{"detail": "Cannot flag a revealed cell"}`

#### SCENARIO 3: GameFinished exception maps to 409

**Scenario ID:** FLAG-BE-001.1-S3

**GIVEN**
* `Game Session.toggle_flag` raises `GameFinished`

**WHEN**
* `POST /games/{id}/flag` is called on a finished game

**THEN**
* the router returns HTTP 409
* the response body is `{"detail": "Game already finished"}`

#### SCENARIO 4: InvalidMove exception maps to 422 for out-of-bounds

**Scenario ID:** FLAG-BE-001.1-S4

**GIVEN**
* `row` or `col` is outside the board dimensions

**WHEN**
* `POST /games/{id}/flag` is called with out-of-bounds coordinates

**THEN**
* the router returns HTTP 422
* the response body is `{"detail": "Invalid coordinates"}`

---

### FLAG-BE-001.2: Game Session — toggle_flag() delegates to Game Engine and persists

**Parent:** FLAG-STORY-001
**Architecture references:**
- [§5.3 Game Session](../architecture/05-building-block-view.md)
- [§5.4 Game Engine](../architecture/05-building-block-view.md)

**Description:** `Game Session.toggle_flag(id, row, col)` loads the game, validates that the cell is not already revealed or the game not finished, calls `Game Engine.toggle_flag(board, row, col)`, and persists the result.

#### SCENARIO 1: toggle_flag() flags a hidden cell

**Scenario ID:** FLAG-BE-001.2-S1

**GIVEN**
* a game exists with `status = "in_progress"` and cell (2, 2) having `state = "hidden"`

**WHEN**
* `Game Session.toggle_flag(id, 2, 2)` is called

**THEN**
* `Game Engine.toggle_flag` sets cell (2, 2) to `state = "flagged"`
* `Persistence.save` is called with the updated `GameState`
* the returned `GameState` has `status = "in_progress"`

#### SCENARIO 2: toggle_flag() raises GameFinished for finished game

**Scenario ID:** FLAG-BE-001.2-S2

**GIVEN**
* a game exists with `status = "won"`

**WHEN**
* `Game Session.toggle_flag(id, 0, 0)` is called

**THEN**
* `GameFinished` exception is raised
* `Persistence.save` is not called

---

### FLAG-BE-001.3: Game Engine — toggle_flag() is a pure function

**Parent:** FLAG-STORY-001
**Architecture references:**
- [§5.4 Game Engine](../architecture/05-building-block-view.md)
- [ADR-006 Pure Functions for Game Logic](../architecture/09-architecture-decisions.md)

**Description:** `Game Engine.toggle_flag(board, row, col)` is a pure function. If the target cell has `state = "hidden"`, it sets `state = "flagged"`. If it is already `"flagged"`, it sets it back to `"hidden"`. It raises `InvalidMove` if the cell is already revealed.

#### SCENARIO 1: Toggle hidden cell to flagged

**Scenario ID:** FLAG-BE-001.3-S1

**GIVEN**
* a board where cell (1, 1) has `state = "hidden"`

**WHEN**
* `Game Engine.toggle_flag(board, 1, 1)` is called

**THEN**
* the returned board has cell (1, 1) with `state = "flagged"`

#### SCENARIO 2: Toggle flagged cell back to hidden

**Scenario ID:** FLAG-BE-001.3-S2

**GIVEN**
* a board where cell (1, 1) has `state = "flagged"`

**WHEN**
* `Game Engine.toggle_flag(board, 1, 1)` is called

**THEN**
* the returned board has cell (1, 1) with `state = "hidden"`

#### SCENARIO 3: Toggle revealed cell raises InvalidMove

**Scenario ID:** FLAG-BE-001.3-S3

**GIVEN**
* a board where cell (1, 1) has `state = "revealed"`

**WHEN**
* `Game Engine.toggle_flag(board, 1, 1)` is called

**THEN**
* `InvalidMove` exception is raised
* the input board is not mutated

---

## FE Sub-Stories

### FLAG-FE-001.1: Cell component — right-click toggles flag

**Parent:** FLAG-STORY-001
**Architecture references:**
- [§5.2 API Layer — POST /games/{id}/flag](../architecture/05-building-block-view.md)
- [§6.4 Subsequent Moves Flow](../architecture/06-runtime-view.md)

**Description:** Each `Cell` component listens for right-click (contextmenu) events. On right-click of a hidden cell, it calls `POST /games/{id}/flag` with the cell's row and column. The component updates locally without waiting for the response.

#### SCENARIO 1: Right-click on hidden cell sends flag request

**Scenario ID:** FLAG-FE-001.1-S1

**GIVEN**
* a `Cell` component has `state = "hidden"`

**WHEN**
* the player right-clicks the cell

**THEN**
* exactly one `POST /games/{id}/flag` request is sent with body `{"row": r, "col": c}`
* the cell visually shows a flag icon immediately

#### SCENARIO 2: Right-click on revealed cell does nothing

**Scenario ID:** FLAG-FE-001.1-S2

**GIVEN**
* a `Cell` component has `state = "revealed"`

**WHEN**
* the player right-clicks the cell

**THEN**
* no `POST /games/{id}/flag` request is sent
* the cell appearance does not change

---

### FLAG-FE-001.2: Flagged cells prevent reveals

**Parent:** FLAG-STORY-001
**Architecture references:**
- [§5.2 API Layer — POST /games/{id}/reveal](../architecture/05-building-block-view.md)

**Description:** A flagged cell is not clickable for reveal. The frontend suppresses click events on cells with `state = "flagged"`.

#### SCENARIO 1: Clicking a flagged cell does not send reveal request

**Scenario ID:** FLAG-FE-001.2-S1

**GIVEN**
* a `Cell` component has `state = "flagged"`

**WHEN**
* the player left-clicks the cell

**THEN**
* no `POST /games/{id}/reveal` request is sent
* the cell appearance does not change

---

## Implementation Order

1. **FLAG-INFRA-001.1** — Confirm no new deployment changes (references GAME-INFRA-001.1)
2. **FLAG-INFRA-001.2** — Verify Persistence.save() updates correctly after flag
3. **FLAG-INFRA-001.3** — Confirm synchronous flow, no event infrastructure
4. **FLAG-INFRA-001.4** — Confirm logging captures `POST /games/{id}/flag` with `game_id`
5. **FLAG-BE-001.3** — `Game Engine.toggle_flag()` (pure, unit-testable)
6. **FLAG-BE-001.2** — `Game Session.toggle_flag()` (depends on BE-001.3)
7. **FLAG-BE-001.1** — `POST /games/{id}/flag` router + error mapping (depends on BE-001.2)
8. **FLAG-FE-001.1** — `Cell` right-click handler (depends on BE-001.1)
9. **FLAG-FE-001.2** — Prevent reveal on flagged cells
10. **FLAG-STORY-001 E2E** — Full flow: click hidden cell → flag appears → flag blocked from reveal
