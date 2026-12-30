<<<<<<< HEAD
# CampusConnect API

This repository contains a Flask API backed by Supabase. There is no frontend in
the current project files; the root `app.py` imports the backend application.

## Run locally

1. Use Python 3.14.10 and install the backend dependencies:

   ```powershell
   cd backend
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   Copy-Item .env.example .env
   ```

2. Set `SUPABASE_URL` and `SUPABASE_PUBLISHABLE_KEY` in `backend/.env`.
3. Start the server from `backend`:

   ```powershell
   python app.py
   ```

The health endpoint is `http://127.0.0.1:5000/`.

## API endpoints

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/api/events` | List events |
| GET | `/api/events/<event_id>` | Get an event |
| POST | `/api/registrations` | Register a user; JSON body: `{"user_id":"<uuid>","event_id":"<uuid>"}` |
| GET | `/api/me/registrations?user_id=<uuid>` | List registrations for a user |
| GET | `/api/events/<event_id>/registrations` | List event registrations |

Registration returns `201` when created and `409` for duplicate or full events.
Invalid IDs return `400`; missing events return `404`.

## Deploy to Render

Push this repository to GitHub, then create a Render Blueprint using
`render.yaml`. Set `SUPABASE_URL` and `SUPABASE_PUBLISHABLE_KEY` when prompted.
The blueprint installs `backend/requirements.txt` and starts Gunicorn with the
Render-provided `PORT`.

## Access and database notes

All API routes are unauthenticated, CORS allows every origin, and the attendee
list endpoint is public. The `user_id` in a request is caller-supplied and is
not verified as the caller's identity. Do not store sensitive attendee data
under this access model. Supabase table permissions and row-level security must
also allow the intended operations for the publishable key; do not put a
service-role key in the application or repository.

Registration checks for duplicates and capacity before inserting. Concurrent
requests can race these checks, so enforce a unique `(user_id, event_id)`
constraint in Supabase; use a database transaction/RPC if capacity must be
strictly enforced under concurrent registrations.
=======
# campusconnect
>>>>>>> 74da227a71a73188cc5b4fc42434272966287ec5
