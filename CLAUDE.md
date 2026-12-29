# Tasky

Personal to-do list web app (CS50x final project). Users sign up, log in and manage their own tasks.

**Stack:** Flask + Flask-Login + Flask-WTF (CSRF only) + Flask-Limiter, waitress in production, PostgreSQL 13+ (psycopg2), Argon2, Jinja templates, plain CSS and JavaScript ES modules. No build step, JS framework, ORM, migrations or tests.

## Working without rereading the project

1. Start from this file. It is enough for small changes.
2. If you need more, use [agents/router.md](agents/router.md) to pick the one spec or source file that applies.
3. Open only the files you will change. The code wins if it contradicts a spec: fix the spec.

## Rules

- **Never install anything.** Tell the user what is needed and the command, and wait: the user installs it. Details in [agents/rules/dependencies.md](agents/rules/dependencies.md).

## Planning

Before starting a piece of work, write its plan in [agents/plan/plan.md](agents/plan/plan.md): the goal, the steps and the files to change. Keep it current while working. The file holds only the current plan, so replace it when new work starts.

## Run

```bash
.venv\Scripts\activate          # Windows
pip install -r requirements.txt
python app.py                   # http://127.0.0.1:5000
```

- Needs a `.env` file (variables listed in `.env.example`). Never print or commit it.
- PostgreSQL must be reachable just to import `app.py`: the pool and the tables are created on import.
- That is the development server. Production uses waitress behind an HTTPS proxy: the command is in `README.md`.
- Debug is off, so restart the server after changing Python, `.sql` or template files.

## Map

```
app.py                 entry point, home page, 404 handler
src/session.py         Flask-Login: User, user loader, unauthorized handler
src/limiter.py         rate limits
src/routes/            blueprints: auth, account, tasks
src/database/db.py     connection pool, create_conn(), table creation
src/database/queries/  Python functions that run the queries
src/database/sql/      one query per .sql file
src/utils/             server-side validators
src/templates/         layouts, components/, pages/
src/static/scripts/    api/ (fetch), modules/ (per page), shared/ (helpers)
src/static/styles/     index.css (variables), layout/, components/, pages/
```

Request flow: `modules/*.js` → `api/*.js` → `routes/*.py` → `queries/*.py` → `sql/*.sql`

## Conventions

- JSON responses are `{"state": bool, "message": str}`, plus `data` when needed. A successful login returns `state` and `redirect`, without `message`.
- API routes other than login and signup live under `/api/` and use `@login_required`.
- Routes read the body with `get_json(silent=True)`, strip strings, validate, then query.
- Every POST, PUT and DELETE needs a CSRF token: use `jsonHeaders()` in `fetch`, or a hidden `csrf_token` field in plain forms.
- Every task query filters by `user_id`, taken from `current_user` and never from the request.
- SQL uses `%s` parameters only. New queries get their own `.sql` file, loaded with `load_sql()`.
- Database access goes through `with create_conn()`, which commits or rolls back by itself.
- Validation rules exist twice: `src/utils/*.py` and `scripts/shared/isValid*.js`. Change both.
- User text goes into the page with `textContent`, never `innerHTML`.
- No inline scripts or styles and no files from other sites: the Content-Security-Policy blocks them.
- Colors come from the variables in `index.css`. Breakpoints: 640px, 1024px, 1600px.
- Code, comments and UI text are in English. Keep the code simple: it is a course project.

## Keeping the docs current

When a change makes a spec, the router or this file wrong, update it in the same change. Keep this file short: details belong in `agents/specs/`.
