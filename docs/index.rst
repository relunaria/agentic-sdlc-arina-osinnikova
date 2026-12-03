Minesweeper Documentation
=========================

Classic Minesweeper as a web app: React + TypeScript frontend, Python + FastAPI
modular monolith backend, SQLite storage, built and run with a single Docker image.
Designed and implemented with AI agents (architecture, requirements, CI/CD and TDD/BDD).

.. toctree::
   :maxdepth: 1
   :caption: Overview:

   README

.. toctree::
   :maxdepth: 1
   :caption: Architecture:

   architecture/01-introduction-and-goals
   architecture/02-constraints
   architecture/03-context-and-scope
   architecture/04-solution-strategy
   architecture/05-building-block-view
   architecture/06-runtime-view
   architecture/07-deployment-view
   architecture/08-cross-cutting-concepts
   architecture/09-architecture-decisions
   architecture/10-quality-requirements
   architecture/11-risks-and-technical-debt
   architecture/12-glossary

.. toctree::
   :maxdepth: 1
   :caption: User Stories:

   user-stories/README
   user-stories/game-creation
   user-stories/cell-reveal
   user-stories/game-outcome
   user-stories/game-resume
   user-stories/flag-toggle
   user-stories/mines-counter
   user-stories/play-again
   user-stories/error-messages

Indices and tables
==================

* :ref:`genindex`
* :ref:`search`
