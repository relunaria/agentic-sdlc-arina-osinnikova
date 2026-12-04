# User Stories — Minesweeper Web Application

## Domain Mapping

| Domain Prefix | Architecture Module(s) | Description |
|---|---|---|
| **GAME** | Game Session + API Layer (`POST /games`, `GET /games/{id}`) | Game lifecycle — creation, retrieval, and continuation |
| **REVEAL** | Game Session + Game Engine + Board Management + API Layer (`POST /games/{id}/reveal`) | Cell reveal, flood fill, first-click mine placement, win/loss |
| **FLAG** | Game Session + Game Engine + API Layer (`POST /games/{id}/flag`) | Flag toggling and mines counter |

---

## Story Inventory

| ID | Title | Domain | Priority | Status | File |
|---|---|---|---|---|---|
| GAME-STORY-001 | Create a new game | GAME | Core | ✅ Implemented | [game-creation.md](./game-creation.md) |
| REVEAL-STORY-001 | Reveal a cell (first click — safe) | REVEAL | Core | ✅ Implemented | [cell-reveal.md](./cell-reveal.md) |
| REVEAL-STORY-002 | Reveal a cell (subsequent moves — win/loss) | REVEAL | Core | ✅ Implemented | [game-outcome.md](./game-outcome.md) |
| GAME-STORY-002 | Resume a game by URL | GAME | Supporting | ✅ Implemented | [game-resume.md](./game-resume.md) |
| FLAG-STORY-001 | Toggle a flag on a cell | FLAG | Supporting | ✅ Implemented | [flag-toggle.md](./flag-toggle.md) |
| FLAG-STORY-002 | See a remaining-mines counter | FLAG | Supporting | ✅ Implemented | [mines-counter.md](./mines-counter.md) |
| GAME-STORY-003 | Start a new game after the current one finishes | GAME | Supporting | ✅ Implemented | [play-again.md](./play-again.md) |
| GAME-STORY-004 | See a clear error message when the backend is unavailable or returns 404/409/422 | GAME | Supporting | ✅ Implemented | [error-messages.md](./error-messages.md) |

---

## Pareto Metrics

📊 **Pareto Progress:** 3/3 core stories written (100% of core stories), 5/5 supporting stories written (100% of supporting stories)
🎯 **Core functionality coverage:** ~80% of 80% target

| Metric | Value |
|---|---|
| Total stories in inventory | 8 |
| Core stories | 3 (GAME-STORY-001, REVEAL-STORY-001, REVEAL-STORY-002) |
| Core share | 37.5% of inventory |
| Supporting stories | 5 (GAME-STORY-002, FLAG-STORY-001, FLAG-STORY-002, GAME-STORY-003, GAME-STORY-004) |
| Architecture modules covered by core | All 5 (API Layer, Game Session, Game Engine, Board Management, Persistence) |
| ADRs covered by core | ADR-002, ADR-004, ADR-005, ADR-006, ADR-007, ADR-008 |

> REVEAL-STORY-003 (mine positions on loss) is covered by REVEAL-BE-002.2 and REVEAL-FE-002.1 in the REVEAL-STORY-002 bundle.
> OBS-STORY-001 (health endpoint + logging) is covered by GAME-INFRA-001.5 and REVEAL-INFRA-001.4 in the GAME-STORY-001 and REVEAL-STORY-001 bundles.

> **Note:** The five supporting stories cover additional UI/UX requirements beyond the minimal playable MVP:
> - **GAME-STORY-002 (Resume):** Enables URL-based game persistence and retrieval.
> - **FLAG-STORY-001 (Flag toggle):** Adds flagging capability for mine marking.
> - **FLAG-STORY-002 (Mines counter):** Displays remaining mines (frontend-only).
> - **GAME-STORY-003 (Play again):** Enables quick restart after win/loss.
> - **GAME-STORY-004 (Error messages):** Improves UX with clear error display.
