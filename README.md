# Minesweeper

Classic Minesweeper built as the final project of the **Agentic SDLC: Building a Software Factory** course (LabSoft-AI, 2026). The game was designed, specified, tested and shipped with AI agents covering every phase of the SDLC: architecture, requirements, CI/CD, TDD/BDD and Git workflow.

**Documentation:** https://relunaria.github.io/agentic-sdlc-arina-osinnikova/

## What the kata solves

The Minesweeper kata is about modelling a game with clear rules and hidden state:

- generating a board with mines and adjacent-mine counts
- revealing cells, with flood fill for empty areas
- detecting win and loss
- keeping mine positions secret from the client until the game is over

This implementation adds a REST API, persistence and a web UI on top of the core logic:

- three difficulties: Beginner (9x9, 10 mines), Intermediate (16x16, 40), Expert (16x30, 99)
- safe first click, mines are placed after the first reveal
- flags on right-click and a remaining-mines counter
- Play again and Change difficulty after a game ends
- resume a game by URL (`/game/{id}`)
- clear error messages when the server is unavailable or returns an error

## Tech stack

- **Backend:** Python 3.12, FastAPI, SQLite
- **Frontend:** React, TypeScript, Vite, React Router
- **Tests:** pytest, Vitest, React Testing Library
- **Delivery:** Docker multi-stage build, GitHub Actions, pre-commit hooks
- **Docs:** Sphinx with the Furo theme, GitHub Pages

## Architecture

A modular monolith (ADR-002). The React app talks to a FastAPI layer, which calls the Game Session. The session uses the Game Engine, a set of pure functions for reveal, flags and win/loss detection (ADR-006), and stores each game in SQLite with the board as JSON (ADR-007).

Other key decisions:

- mines are placed on the first reveal, so the first click is always safe (ADR-004)
- the API never exposes the domain model directly: hidden cells carry only position and state (ADR-005)
- domain errors are mapped to HTTP 404, 409 and 422 in the API layer (ADR-008)
- one Docker image serves both the API and the built frontend (ADR-009)

The full arc42 documentation with all ADRs is in `docs/architecture/` and on the documentation site.

## Build and run

Requires Docker.

```bash
docker build -t minesweeper .
docker run --rm -p 8000:8000 minesweeper
```

Then open http://localhost:8000.

## Run tests

Backend tests run in the `test` stage of the Docker image:

```bash
docker build --target test -t kata-tests .
docker run --rm kata-tests
```

Frontend tests:

```bash
cd frontend
npm ci
npm test
```

Both suites also run in GitHub Actions on every push and pull request.

## Project structure

- `src/minesweeper/` - backend: API, game session, game engine, board, persistence
- `tests/` - backend unit, API, infrastructure and end-to-end tests
- `frontend/src/` - React app and its tests, story-level tests in `e2e/`
- `docs/architecture/` - arc42 documentation and ADRs
- `docs/user-stories/` - user stories with BDD scenarios
- `.kiro/agents/` - AI agents used to build the project
- `.github/workflows/` - CI and documentation deployment
- `scripts/hooks/` - Git hooks, including the commit message check
- `Dockerfile` - multi-stage build: frontend, test, app
- `Dockerfile.frontend` - frontend test image used in CI

## How it was built

Each feature starts from a user story in `docs/user-stories/`. Every BDD scenario has an ID (for example `FLAG-BE-001.3-S1`) and is implemented test-first: a failing test, the code to make it pass, then a commit with the scenario ID in the message. Tests follow GIVEN / WHEN / THEN and carry the scenario ID in their names. Commit messages follow `#<issue> <type>(<scope>): <description>`.

## Course progress

- [x] Module 1: Git, workflow agent
- [x] Module 2: Software Architecture, arc42 design agent
- [x] Module 3: Software Requirements, user story derivation agent
- [x] Module 4: CI/CD, deployment pipeline agent
- [x] Module 5: TDD/BDD, multi-agent test system
- [x] Module 6: Final Project, Minesweeper kata

## Author

Arina Osinnikova, [@relunaria](https://github.com/relunaria)

## License

[MIT](https://github.com/relunaria/agentic-sdlc-arina-osinnikova/blob/master/LICENSE)
