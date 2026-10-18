# 📦 SmartWarehouse

*Real-time inventory management that turns the classic OS **Producer–Consumer problem** into an interactive web app.*

![React](https://img.shields.io/badge/Frontend-React-blue?style=flat-square)
![Flask](https://img.shields.io/badge/Backend-Flask-black?style=flat-square)
![SQLite](https://img.shields.io/badge/Database-SQLite-orange?style=flat-square)
![Socket.IO](https://img.shields.io/badge/Real--time-Socket.IO-yellow?style=flat-square)

## About

Producer threads (suppliers) add items to a shared, bounded warehouse buffer, while consumer threads (customers) remove them. Access is coordinated with **semaphores** and **mutex locks** so there are no race conditions, and a live React dashboard shows every change the moment it happens over WebSockets. Each transaction is logged to SQLite.

## Core OS concepts

- **Bounded buffer**: a finite shared inventory (default capacity 50)
- **Producer / consumer threads**: real OS threads that add and remove items at configurable rates
- **Semaphores** (`empty_slots`, `full_slots`): producers block when the warehouse is full, consumers block when it is empty
- **Mutex lock**: guards the critical section around the shared buffer
- **Live controls**: start, pause, resume and stop the simulation, add or remove threads and change their rates while it runs

## Tech stack

| Layer     | Technology |
|-----------|------------|
| Frontend  | React 18, Tailwind CSS, Recharts, Lucide icons, Socket.IO client |
| Backend   | Python, Flask, Flask-SocketIO (threading mode), gunicorn |
| Database  | SQLite (transaction log) |
| Real-time | WebSockets via Socket.IO |

## Project structure

```
app.py               Flask API, Socket.IO events, serves the built React app
warehouse.py         Bounded buffer (the shared resource)
synchronization.py   Semaphores and mutex
threads.py           Producer, consumer and thread-manager classes
logger.py            SQLite transaction log
src/, public/        React frontend
Dockerfile           Builds the frontend and runs everything as a single service
render.yaml          One-click Render blueprint
```

## Run locally

You need Python 3.10+ and Node 18+.

```bash
# 1. Backend  (terminal 1)
pip install -r requirements.txt
python app.py                    # http://localhost:5000

# 2. Frontend (terminal 2)
npm install
npm start                        # http://localhost:3000, proxies /api and /socket.io to Flask
```

Or run it exactly as it runs in production, as a single service:

```bash
npm install && npm run build     # creates ./build
pip install -r requirements.txt
gunicorn --worker-class gthread --workers 1 --threads 100 --bind 0.0.0.0:5000 app:app
```

or with Docker:

```bash
docker build -t smartwarehouse .
docker run -p 5000:10000 smartwarehouse    # http://localhost:5000
```

## Deploy

This app keeps its warehouse state and worker threads in memory and holds WebSocket connections open, so it needs a host that runs a **long-lived server**. Static or serverless platforms (Vercel, Netlify, GitHub Pages) will not work for the backend.

### Render (free tier)

1. Push this repo to GitHub.
2. In Render: **New → Blueprint** and select the repo. `render.yaml` configures everything.
3. Wait for the build to finish, then open the `https://<name>.onrender.com` URL.

Railway, Fly.io, Google Cloud Run (with min instances ≥ 1) and any VPS also work, because they just run the `Dockerfile`.

> **Free-tier note:** Render's free plan sleeps after ~15 minutes of inactivity, which resets the in-memory warehouse and wipes the SQLite log. The first visit after a sleep takes about a minute to wake up.

> **Keep it to one worker.** The buffer and semaphores live in one process's memory. Running more than one gunicorn worker (or scaling to more than one instance) would give each its own separate warehouse.

## Configuration (environment variables)

| Variable | Default | Purpose |
|----------|---------|---------|
| `PORT` | `5000` (`10000` in Docker) | Port to listen on; hosts usually set this for you |
| `CORS_ORIGINS` | `*` | Allowed origins for API and WebSocket; use a comma-separated list to restrict |
| `WAREHOUSE_CAPACITY` | `50` | Buffer size |
| `MAX_PRODUCERS` / `MAX_CONSUMERS` | `10` | Server-side cap on simulated threads |
| `DB_PATH` | `logs/transactions.db` | Location of the SQLite log |
| `REACT_APP_API_URL` | *(same origin)* | Build-time only; set it only if the API is on a different domain than the UI |

See `.env.example`.

## API

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/healthz` | Health check |
| GET | `/api/status` | Warehouse stats, thread counts, simulation state |
| GET | `/api/inventory` | Current items |
| GET | `/api/logs?limit=&action=` | Transaction history |
| GET | `/api/statistics` | Totals and per-category breakdown |
| POST | `/api/simulation/{start,stop,pause,resume}` | Control the simulation |
| POST | `/api/threads/{add,remove}_{producer,consumer}` | Add or remove threads |
| POST | `/api/threads/set_rate` | Change the producer or consumer rate |
| POST | `/api/logs/clear` | Clear the transaction log |

Socket.IO events: `item_added`, `item_removed`, `simulation_started`, `simulation_stopped`, `simulation_paused`, `simulation_resumed`.

## Roadmap

- User accounts and authentication
- Analytics and demand-forecasting module
- Email alerts for low stock
- Persistent state across restarts
