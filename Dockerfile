# ---- Frontend build ----
FROM node:24-slim AS frontend
WORKDIR /frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npx vite build

# ---- Python base (dependencies first, cached layer) ----
FROM python:3.12-slim AS base
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY src/ src/
ENV PYTHONPATH=/app/src

# ---- Tests: docker build --target test -t kata-tests . && docker run --rm kata-tests ----
FROM base AS test
COPY tests/ tests/
CMD ["pytest", "tests/", "-v", "--tb=short"]

# ---- App (default): docker build -t minesweeper . && docker run -p 8000:8000 minesweeper ----
FROM base AS app
COPY --from=frontend /frontend/dist /app/static
ENV STATIC_DIR=/app/static \
    DATABASE_PATH=/data/games.db
RUN mkdir -p /data
EXPOSE 8000
CMD ["uvicorn", "minesweeper.api:app", "--host", "0.0.0.0", "--port", "8000"]
