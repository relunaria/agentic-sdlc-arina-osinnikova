# FLAG-STORY-002: See a remaining-mines counter

**Priority:** Supporting
**Architecture references:**
- [§1.1 Requirements Overview — mines counter](../architecture/01-introduction-and-goals.md)
- [§4.4 API Design](../architecture/04-solution-strategy.md)
- [ADR-001 Technology Stack](../architecture/09-architecture-decisions.md)

---

## Original Story

AS A player
I WANT to see how many mines remain to be flagged
SO THAT I can track my progress and avoid over-flagging

### SCENARIO 1: Counter displays correct remaining mines for Beginner difficulty

**Scenario ID:** FLAG-STORY-002-S1

**GIVEN**
* the current game has `difficulty = "Beginner"` (10 total mines)
* the player has placed 3 flags

**WHEN**
* the frontend renders the board header

**THEN**
* the mines counter displays `7`
* the calculation is `total_mines (10) - placed_flags (3) = 7`

### SCENARIO 2: Counter displays correct remaining mines for Expert difficulty

**Scenario ID:** FLAG-STORY-002-S2

**GIVEN**
* the current game has `difficulty = "Expert"` (99 total mines)
* the player has placed 15 flags

**WHEN**
* the frontend renders the board header

**THEN**
* the mines counter displays `84`
* the calculation is `total_mines (99) - placed_flags (15) = 84`

---

## INFRA Sub-Stories

### FLAG-INFRA-002.1: Deployment — no new Docker or pytest changes required

**Parent:** FLAG-STORY-002
**Architecture references:**
- [GAME-INFRA-001.1](./game-creation.md)
- [GAME-INFRA-001.2](./game-creation.md)
- [REVEAL-INFRA-001.1](./cell-reveal.md)
- [FLAG-INFRA-001.1](./flag-toggle.md)
- [§7.2 Runtime Environment](../architecture/07-deployment-view.md)

**Description:** The Dockerfile, `requirements.txt`, `src/`/`tests/` layout, and `PYTHONPATH` were fully established in GAME-INFRA-001.1 and GAME-INFRA-001.2. This story adds no backend changes; frontend-only tests run inside the same `kata-tests` image.

#### SCENARIO 1: Counter tests run inside the existing kata-tests image

**Scenario ID:** FLAG-INFRA-002.1-S1

**GIVEN**
* the `kata-tests` image was built as defined in GAME-INFRA-001.1
* test files for the mines counter exist under `tests/` (frontend tests)

**WHEN**
* `docker run --rm kata-tests` is executed

**THEN**
* pytest discovers and runs the mines counter tests without any image rebuild or Dockerfile change
* the suite exits with code 0

---

### FLAG-INFRA-002.2: No event infrastructure required (synchronous REST)

**Parent:** FLAG-STORY-002
**Architecture references:**
- [ADR-002 Modular Monolith](../architecture/09-architecture-decisions.md)

**Description:** The mines counter is a frontend-only calculation based on `difficulty` and the count of flagged cells in the game state. No backend endpoint or event infrastructure is required.

#### SCENARIO 1: Counter calculation is performed in the frontend without backend calls

**Scenario ID:** FLAG-INFRA-002.2-S1

**GIVEN**
* the `Board` component has rendered with a game state containing 10 mines total and 3 flagged cells

**WHEN**
* the counter component renders

**THEN**
* no API call is made to calculate the counter
* the counter displays `7` based on frontend calculation

---

### FLAG-INFRA-002.3: No data store changes required

**Parent:** FLAG-STORY-002
**Architecture references:**
- [GAME-INFRA-001.3](./game-creation.md)

**Description:** The mines counter is computed in the frontend. No database schema changes are needed. The existing `games` table already stores `difficulty`, which the frontend uses for the total mines lookup.

---

### FLAG-INFRA-002.4: Monitoring — no additional logging required

**Parent:** FLAG-STORY-002
**Architecture references:**
- [GAME-INFRA-001.5](./game-creation.md)

**Description:** The mines counter does not generate any new backend requests or require additional logging. The existing logging infrastructure (GAME-INFRA-001.5) remains unchanged.

---

## BE Sub-Stories

### FLAG-BE-002.1: No backend changes required

**Parent:** FLAG-STORY-002
**Architecture references:**
- [§1.1 Requirements Overview — mines counter](../architecture/01-introduction-and-goals.md)

**Description:** The mines counter is computed entirely in the frontend. The backend does not need a new endpoint or any changes to existing endpoints. The `difficulty` field in the game state response is sufficient for the frontend to determine the total mines.

#### SCENARIO 1: Existing game state responses include difficulty field

**Scenario ID:** FLAG-BE-002.1-S1

**GIVEN**
* the backend returns a game state via `GET /games/{id}` or `POST /games/{id}/reveal`

**WHEN**
* the frontend receives the response

**THEN**
* the response contains `difficulty: "Beginner" | "Intermediate" | "Expert"`
* no additional fields are needed for counter calculation

---

## FE Sub-Stories

### FLAG-FE-002.1: Mines counter component renders correct count

**Parent:** FLAG-STORY-002
**Architecture references:**
- [§1.1 Requirements Overview — mines counter](../architecture/01-introduction-and-goals.md)
- [ADR-001 Technology Stack](../architecture/09-architecture-decisions.md)

**Description:** A `MinesCounter` component displays the remaining mines. It receives `difficulty` and `flaggedCellCount` as props and computes `total_mines - flaggedCellCount`. The total mines are determined by a simple lookup: Beginner = 10, Intermediate = 40, Expert = 99.

#### SCENARIO 1: Counter displays correct count for Beginner

**Scenario ID:** FLAG-FE-002.1-S1

**GIVEN**
* `difficulty = "Beginner"` (10 mines total)
* `flaggedCellCount = 2`

**WHEN**
* the `MinesCounter` component renders

**THEN**
* the displayed text is `7`
* no API call is made

#### SCENARIO 2: Counter updates when flags are added or removed

**Scenario ID:** FLAG-FE-002.1-S2

**GIVEN**
* the game state is updated and `flaggedCellCount` increases from 2 to 4
* `difficulty = "Intermediate"` (40 mines total)

**WHEN**
* the component re-renders

**THEN**
* the displayed text updates to `36`

---

## Implementation Order

1. **FLAG-INFRA-002.1** — Confirm no new deployment changes (references GAME-INFRA-001.1)
2. **FLAG-INFRA-002.2** — Confirm counter is frontend-only, no event infrastructure
3. **FLAG-INFRA-002.3** — Confirm no database changes
4. **FLAG-INFRA-002.4** — Confirm no additional logging needed
5. **FLAG-BE-002.1** — Confirm no backend changes required
6. **FLAG-FE-002.1** — `MinesCounter` component implementation
7. **FLAG-STORY-002 E2E** — Full flow: game starts → counter shows total → flags added → counter decrements
