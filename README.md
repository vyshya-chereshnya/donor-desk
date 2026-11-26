# Donor Desk

A small serverless CRM for a charity fund: the team signs in with a work email and manages donors through a web interface.

Built as a learning project to practise backend development on AWS.

## Stack

- **Backend:** Python 3.12 on AWS Lambda, API Gateway (HTTP API), Serverless Framework
- **Database:** PostgreSQL on Supabase
- **Auth:** Supabase Auth (JWT, verified in every Lambda)
- **Frontend:** HTML, CSS, JavaScript

## Architecture

```
Browser ──► API Gateway ──► Lambda (Python) ──► PostgreSQL (Supabase)
   │                           │
   └── Supabase Auth ──► JWT ──┘ checked on every request
```

- The frontend signs in through Supabase Auth and sends the JWT in the `Authorization` header.
- Each Lambda verifies the token's signature, expiry, issuer and audience, then checks that the email belongs to the allowed company domain.

## API

| Method | Path | Description |
| --- | --- | --- |
| GET | `/donors` | List all donors |
| POST | `/donors` | Create a donor |
| GET | `/donor/{id}` | Get one donor |
| PATCH | `/donor/{id}` | Update only the fields sent |
| DELETE | `/donor/{id}` | Delete a donor |

Errors always come back as JSON: `{"error": "..."}` with the matching status code (400, 401, 403, 404, 409).

## Project structure

```
backend/
  src/
    handlers/       # Lambda entry points: parse the request, return a response
    repositories/   # SQL queries
    common/         # auth, database connection, response helpers
  serverless.yml    # functions, routes, environment
frontend/
  index.html        # sign-in screen and donor table
```

## Run it yourself

1. Create a Supabase project with a `donors` table (`id`, `name`, `email` unique, `country`, `created_at`).
2. In `backend/`, copy `.env.example` to `.env` and fill in your connection string.
3. Set `SUPABASE_URL` and `ALLOWED_EMAIL_DOMAIN` in `serverless.yml`.
4. Deploy:
   ```bash
   cd backend
   npm install
   serverless deploy
   ```
5. In `frontend/index.html`, set `API_URL`, `SUPABASE_URL` and `SUPABASE_KEY`, then serve it:
   ```bash
   cd frontend
   python3 -m http.server 8000
   ```

## What I learned

- Debugging CORS: the setting was ignored because of one missing indent in the YAML config.
- Keeping SQL column order and response fields in sync: a mismatch once showed a donor's name in the country field.
- Handling database constraints: duplicate emails and deleting a donor who has donations now return a clear `409` instead of a server error.
- Splitting code into handlers, repositories and shared helpers instead of one large file.