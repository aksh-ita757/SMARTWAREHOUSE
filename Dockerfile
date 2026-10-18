# ---------- Stage 1: build the React frontend ----------
FROM node:22-alpine AS frontend
WORKDIR /app
COPY package.json package-lock.json* ./
# Reproducible install when a lockfile is committed, plain install otherwise.
RUN if [ -f package-lock.json ]; then npm ci; else npm install; fi
COPY public ./public
COPY src ./src
COPY tailwind.config.js postcss.config.js ./
RUN npm run build

# ---------- Stage 2: Flask + Socket.IO server that also serves the build ----------
FROM python:3.12-slim
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PORT=10000

WORKDIR /app
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py warehouse.py synchronization.py threads.py logger.py ./
COPY --from=frontend /app/build ./build

# Run as a non-root user; logs/ holds the SQLite transaction log.
RUN useradd --create-home appuser && mkdir -p /app/logs && chown -R appuser /app
USER appuser

EXPOSE 10000

# IMPORTANT: exactly ONE worker. The warehouse buffer, semaphores and producer/consumer
# threads live in this process's memory, so more workers would each get their own copy.
# Concurrency comes from threads (long-polling + WebSocket connections each hold one).
CMD gunicorn --worker-class gthread --workers 1 --threads 100 \
    --bind 0.0.0.0:${PORT} --timeout 120 --access-logfile - app:app
