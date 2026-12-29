# Architecture

Flask renders the pages. JavaScript then uses `fetch` for the forms and the task list, without reloading.

## Startup

`app.py` runs in this order, and the order matters:

1. `load_dotenv()`, before importing anything from `src/`, because `db.py` reads the variables on import.
2. Importing `src/database/db.py` opens the pool (2 connections, up to 10).
3. `SECRET_KEY` is checked (the app stops if it has fewer than 32 characters) and the cookie, session and request size settings are applied.
4. `login_manager.init_app(app)` `CSRFProtect(app)` and `limiter.init_app(app)`, then `init_db()` creates the tables if they do not exist.
5. The `auth`, `account` and `tasks` blueprints are registered.

`.env` variables: `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PWD`, `SECRET_KEY`, `HTTPS` (optional, `true` only over HTTPS).

In production, `waitress-serve` imports `app:app` and runs the same steps. It uses one process with 8 threads, under the pool's limit of 10 connections. The commands, for an own server and for Render, are in `README.md`.

Two versions are published, each with its own database: the `v1` branch (v1.0 with responsive design) and `main`.

## Endpoints

| Method | Path | Session | Body | Errors |
| --- | --- | --- | --- | --- |
| GET | `/` | yes | | |
| GET | `/config` | yes | | |
| GET | `/signup`, `/login` | no | | |
| POST | `/signup` | no | `name`, `email`, `pwd` | 400, 409, 429, 500 |
| POST | `/login` | no | `email`, `pwd` | 401, 429, 500 |
| POST | `/logout` | no | form, not JSON | |
| POST | `/api/account/change-password` | yes | `current_pwd`, `new_pwd` | 400, 403, 429, 500 |
| GET | `/api/account/sessions/getall` | yes | | 500 |
| DELETE | `/api/account/sessions/delete` | yes | `id` | 400, 404, 500 |
| DELETE | `/api/account/delete` | yes | `pwd` | 403, 429, 500 |
| GET | `/api/tasks/getall` | yes | | 500 |
| POST | `/api/tasks/create` | yes | `name`, `description` | 400, 429, 500 |
| PUT | `/api/tasks/update` | yes | `id`, `name`, `description` | 400, 404, 429, 500 |
| DELETE | `/api/tasks/delete` | yes | `id` | 400, 404, 429, 500 |

- JSON answers have `state` and `message`, and every success is a 200. The one exception is a successful login, which has `state` and `redirect` but no `message`.
- A session in `sessions/getall` is `{id, device, created_at, current}`. `sessions/delete` answers 400 for the current session, which is closed with `/logout`.
- `getall` returns a list in `data`; `create` and `update` return one task. A task is `{id, name, description, created_at}`, with the date in ISO format.
- Every POST, PUT and DELETE needs the CSRF token. Without a valid one the answer is 400 in JSON, before the session is checked; `/logout` redirects to `/` instead.
- An `after_request` in `app.py` adds the security headers to every answer.
- Rate limits are decorators from `src/limiter.py`, placed under `@login_required`. The 429 answer is in `app.py`.
- Any request with a body over 16 KB answers 413 in JSON, from a `before_request` in `app.py`.
- `description` must be sent as a string, even if empty.
- Without a session, `/api/*` answers 401 in JSON and pages redirect to `/login?next=...`. The login ignores `next`.

## Database

Tables are defined in `init_db()`:

- `users`: `id` UUID, `name`, `mail` UNIQUE, `password` (Argon2 hash).
- `sessions`: `id` UUID (what the session cookie stores), `user_id` → `users.id`, `created_at` TIMESTAMPTZ, `device` (short text made from the `User-Agent` by `utils/getDevice.py`). One row per device; each log in deletes the expired ones.
- `tasks`: `id` UUID, `user_id` → `users.id`, `name`, `description`, `created_at` TIMESTAMPTZ.

All columns are NOT NULL and the text ones are VARCHAR(255). Things to know:

- There are no migrations. `CREATE TABLE IF NOT EXISTS` does not alter existing tables, so a new column also needs an `ALTER TABLE ... ADD COLUMN IF NOT EXISTS` in `init_db()`.
- Databases created before the `sessions` table may have a `users.session_id` column. Nothing uses it.
- The foreign keys have no `ON DELETE CASCADE`. `delete_user()` deletes the sessions and tasks first, in the same transaction.
- The email column is `mail`, but the JSON field is `email`.
- Rows are dictionaries (`RealDictCursor`).
- `create_conn()` lends a connection, commits at the end or rolls back on error, and returns it to the pool.
- `.sql` files are read once, on import. The signup `INSERT` is the exception: it is written inside `routes/auth.py`.
- `fetch_email()` returns `None` if the user does not exist and `False` if the database failed.

## Frontend

- `api/`: one function per endpoint. Returns the JSON and does not check the HTTP status, so callers look at `response.state`.
- `modules/`: behavior of each page. Forms follow the same steps: strip, validate, `setFormDisabled(true)`, request, show the message, `setFormDisabled(false)` in `finally`.
- `shared/`: helpers without page logic. `jsonHeaders()` gives the headers for every request with a body, including the CSRF token that the layouts put in a `<meta>` tag. `showFormError` and `showFormSuccess` look for `.content-form-error` and `.content-form-success` inside the card they receive.

On the configuration page, `config.js` imports `loadSessions()` from `sessions.js` to reload the list after changing the password.

On the home page, `modal.js` owns the modal state (`editingId`, which is `null` when creating) and `list.js` imports it to submit and update the list.

Modules read form fields by position (`const [name, description] = form.elements`), so the order of the inputs in the HTML matters.

Pages define the `scripts` block inside `content`, and the layouts also have it, so the tag is rendered twice. This is harmless with `type="module"`, which runs once per file, but a classic script would run twice.

## Adding things

**An endpoint:** `.sql` file → function in `queries/` → route in `routes/` → function in `scripts/api/` → use it from `scripts/modules/`.

**A page:** template in `pages/` that extends `AppLayout.html` or `AuthLayout.html`, its CSS in `styles/pages/` and its module in `scripts/modules/`. Add it to `components/menu.html` if it needs a link.

**A blueprint:** also register it in `app.py`.
