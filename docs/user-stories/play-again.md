# GAME-STORY-003: Start a new game after the current one finishes

**Priority:** Supporting
**Architecture references:**
- [§1.1 Requirements Overview — play again](../architecture/01-introduction-and-goals.md)
- [§5.2 API Layer — POST /games](../architecture/05-building-block-view.md)
- [§4.4 API Design](../architecture/04-solution-strategy.md)
- [ADR-001 Technology Stack](../architecture/09-architecture-decisions.md)

---

## Original Story

AS A player
I WANT to start a new game after the current one finishes
SO THAT I can continue playing without navigating back to the difficulty selector

### SCENARIO 1: After winning, "Play again" button creates a new game with same difficulty

**Scenario ID:** GAME-STORY-003-S1

**GIVEN**
* a game exists with `status = "won"`
* the game difficulty is `"Beginner"`

**WHEN**
* the player clicks the "Play again" button

**THEN**
* the frontend calls `POST /games` with `{"difficulty": "Beginner"}`
* the backend returns HTTP 201 with a new game state
* the frontend navigates to the new game's URL

### SCENARIO 2: After losing, "Play again" button creates a new game with same difficulty

**Scenario ID:** GAME-STORY-003-S2

**GIVEN**
* a game exists with `status = "lost"`
* the game difficulty is `"Expert"`

**WHEN**
* the player clicks the "Play again" button

**THEN**
* the frontend calls `POST /games` with `{"difficulty": "Expert"}`
* the backend returns HTTP 201 with a new game state
* the frontend navigates to the new game's URL

### SCENARIO 3: "Change difficulty" button navigates back to difficulty selector

**Scenario ID:** GAME-STORY-003-S3

**GIVEN**
* a game exists with `status = "won"` or `status = "lost"`

**WHEN**
* the player clicks the "Change difficulty" button

**THEN**
* the frontend navigates to the root path `/`
* the difficulty selector is displayed

---

## INFRA Sub-Stories

### GAME-INFRA-003.1: Deployment — no new Docker or pytest changes required

**Parent:** GAME-STORY-003
**Architecture references:**
- [GAME-INFRA-001.1](./game-creation.md)
- [GAME-INFRA-001.2](./game-creation.md)
- [REVEAL-INFRA-001.1](./cell-reveal.md)
- [FLAG-INFRA-001.1](./flag-toggle.md)
- [§7.2 Runtime Environment](../architecture/07-deployment-view.md)

**Description:** The Dockerfile, `requirements.txt`, `src/`/`tests/` layout, and `PYTHONPATH` were fully established in GAME-INFRA-001.1 and GAME-INFRA-001.2. This story adds no backend changes; frontend-only tests run inside the same `kata-tests` image.

#### SCENARIO 1: Play-again tests run inside the existing kata-tests image

**Scenario ID:** GAME-INFRA-003.1-S1

**GIVEN**
* the `kata-tests` image was built as defined in GAME-INFRA-001.1
* test files for the play-again flow exist under `tests/` (frontend tests)

**WHEN**
* `docker run --rm kata-tests` is executed

**THEN**
* pytest discovers and runs the play-again tests without any image rebuild or Dockerfile change
* the suite exits with code 0

---

### GAME-INFRA-003.2: No event infrastructure required (synchronous REST)

**Parent:** GAME-STORY-003
**Architecture references:**
- [ADR-002 Modular Monolith](../architecture/09-architecture-decisions.md)

**Description:** The play-again flow uses the existing `POST /games` endpoint. No event infrastructure is introduced. The flow is fully synchronous.

#### SCENARIO 1: Play-again uses existing synchronous flow

**Scenario ID:** GAME-INFRA-003.2-S1

**GIVEN**
* the player clicks "Play again"

**WHEN**
* the frontend calls `POST /games`

**THEN**
* the response is returned in the same HTTP transaction
* no outbound message is published to any queue or topic

---

### GAME-INFRA-003.3: No data store changes required

**Parent:** GAME-STORY-003
**Architecture references:**
- [GAME-INFRA-001.3](./game-creation.md)

**Description:** The mines counter is computed in the frontend. No database schema changes are needed. The existing `games` table already stores `difficulty`, which the frontend uses for the total mines lookup.

---

### GAME-INFRA-003.4: Monitoring — no additional logging required

**Parent:** GAME-STORY-003
**Architecture references:**
- [GAME-INFRA-001.5](./game-creation.md)

**Description:** The play-again flow uses the existing `POST /games` endpoint, which is already logged. No additional logging is needed.

---

## BE Sub-Stories

### GAME-BE-003.1: No backend changes required

**Parent:** GAME-STORY-003
**Architecture references:**
- [§5.2 API Layer — POST /games](../architecture/05-building-block-view.md)

**Description:** The play-again flow uses the existing `POST /games` endpoint. No new endpoints or changes to existing endpoints are required. The frontend simply calls the same endpoint used for initial game creation.

#### SCENARIO 1: Existing POST /games endpoint handles play-again requests

**Scenario ID:** GAME-BE-003.1-S1

**GIVEN**
* the backend implements `POST /games` with difficulty parameter

**WHEN**
* `POST /games` is called with `{"difficulty": "Beginner"}`

**THEN**
* the backend returns HTTP 201 with a new game state
* no additional logic is needed for play-again

---

## FE Sub-Stories

### GAME-FE-003.1: Game over banner with Play again and Change difficulty buttons

**Parent:** GAME-STORY-003
**Architecture references:**
- [§1.1 Requirements Overview — play again](../architecture/01-introduction-and-goals.md)
- [ADR-001 Technology Stack](../architecture/09-architecture-decisions.md)

**Description:** A `GameOverBanner` component displays after a win or loss. It shows a message ("You Win!" or "Game Over"), the difficulty of the finished game, and two buttons: "Play again" (creates new game with same difficulty) and "Change difficulty" (navigates to `/`).

#### SCENARIO 1: Win banner shows "Play again" and "Change difficulty" buttons

**Scenario ID:** GAME-FE-003.1-S1

**GIVEN**
* the game state has `status = "won"` and `difficulty = "Beginner"`

**WHEN**
* the `GameOverBanner` component renders

**THEN**
* a "You Win!" message is visible
* the difficulty "Beginner" is displayed
* a "Play again" button is visible
* a "Change difficulty" button is visible

#### SCENARIO 2: "Play again" button creates new game with same difficulty

**Scenario ID:** GAME-FE-003.1-S2

**GIVEN**
* the `GameOverBanner` component has rendered for a game with `difficulty = "Expert"`

**WHEN**
* the player clicks the "Play again" button

**THEN**
* exactly one `POST /games` request is sent with `{"difficulty": "Expert"}`
* the frontend navigates to the new game's URL

#### SCENARIO 3: "Change difficulty" button navigates to difficulty selector

**Scenario ID:** GAME-FE-003.1-S3

**GIVEN**
* the `GameOverBanner` component has rendered

**WHEN**
* the player clicks the "Change difficulty" button

**THEN**
* the browser URL changes to `/`
* the difficulty selector is displayed

---

## Implementation Order

1. **GAME-INFRA-003.1** — Confirm no new deployment changes (references GAME-INFRA-001.1)
2. **GAME-INFRA-003.2** — Confirm play-again uses existing synchronous flow
3. **GAME-INFRA-003.3** — Confirm no database changes
4. **GAME-INFRA-003.4** — Confirm no additional logging needed
5. **GAME-BE-003.1** — Confirm no backend changes required
6. **GAME-FE-003.1** — `GameOverBanner` component with buttons
7. **GAME-STORY-003 E2E** — Full flow: game ends → banner appears → play again or change difficulty
