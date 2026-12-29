# Plan: close the security gaps

Status: all steps done.

## Goal

Close the gaps listed in `agents/specs/security.md`, plus four found while preparing this plan, without changing the stack or how the app is used.

What already works stays as it is: Argon2, `%s` parameters, ownership filters in SQL, `textContent`, server-side validation.

## Gaps

| # | Gap | Risk | Step |
| --- | --- | --- | --- |
| 1 | No limit on login attempts, sign ups or password checks | High | 3 |
| 2 | Changing the password does not close other sessions | High | 4 |
| 3 | No CSRF tokens; `/logout` is exposed | Medium | 2 |
| 4 | Cookie without `Secure` or `SameSite` | Medium | 1 |
| 5 | Development server, unpinned dependencies | Medium | 1, 7 |
| 6 | Login answers faster when the email does not exist | Medium | 5 |
| 7 | No security headers | Medium | 6 |
| 8 | New: the app starts with an empty or short `SECRET_KEY` | High if it happens | 1 |
| 9 | New: no maximum request size | Medium | 1 |
| 10 | New: a NUL character (`\x00`) in a name or description causes a 500 | Low | 5 |
| 11 | New: private pages and API answers can stay in the browser cache | Low | 6 |

## Steps

Each step can be tested and committed on its own.

### 1. Configuration and dependencies (done)

- `requirements.txt`: pin the installed versions: Flask 3.1.3, Flask-Login 0.6.3, python-dotenv 1.2.5, psycopg2 2.9.13, argon2-cffi 25.1.0. Pin each new package when it is added.
- `app.py`:
  - Stop at startup with a clear message if `SECRET_KEY` has fewer than 32 characters.
  - `SESSION_COOKIE_SAMESITE = "Lax"`.
  - `SESSION_COOKIE_SECURE`: true when the new variable `HTTPS=true`. It stays off locally, where the app uses HTTP.
  - `PERMANENT_SESSION_LIFETIME`: 7 days. Flask also uses it as the maximum age of the signed cookie (31 days by default).
  - `MAX_CONTENT_LENGTH`: 16 KB, enough for every form.
  - JSON answer for 413.
- `.env.example`, `README.md`: document `HTTPS` and how to generate the key: `python -c "import secrets; print(secrets.token_hex(32))"`.

The routes catch `Exception`, which includes Flask's 413 error, so the size is checked in a `before_request`.

### 2. CSRF tokens (new package: Flask-WTF, only for `CSRFProtect`) (done)

- `app.py`: enable `CSRFProtect`, with `WTF_CSRF_TIME_LIMIT = None` so the token lasts as long as the session and a tab left open keeps working.
- `app.py`: handler for `CSRFError`. JSON 400 "Your session has expired. Please reload the page."; for `/logout`, redirect to `/`, which goes to the login if there is no session.
- `AppLayout.html`, `AuthLayout.html`: `<meta name="csrf-token" content="{{ csrf_token() }}">`.
- `components/header.html`: hidden `csrf_token` field in the logout form.
- New `scripts/shared/jsonHeaders.js`: returns `Content-Type` and `X-CSRFToken`. Use it in every POST, PUT and DELETE of `api/auth.js`, `api/config.js` and `api/tasks.js`.

### 3. Rate limits (new package: Flask-Limiter) (done)

- New `src/limiter.py` with the limiter, so the blueprints can import it without importing `app.py`.

| Route | Limit | Counted by |
| --- | --- | --- |
| `POST /login` | 5 failed attempts per 15 minutes | IP + email |
| `POST /login` | 20 per minute | IP |
| `POST /signup` | 5 per hour, without counting validation errors | IP |
| Change password and delete account, together | 5 failed attempts per 15 minutes | user |
| Create, update and delete task, together | 60 per minute | user |

- `app.py`: JSON 429 "Too many attempts. Please try again later.", and a log line with the route and IP, without the email or password.
- The forms already show `message`, so they need no changes.
- The login limit does not count by email alone: anyone could lock another user out.
- Counters live in memory: they reset on restart and are not shared between processes. This is enough for the single process in step 7. More processes would need Redis.

### 4. Close other sessions when the password changes (done)

Today the cookie stores the user id, which never changes. It will store a random `session_id` that can be replaced.

- `db.py`: after creating `users`, run `ALTER TABLE users ADD COLUMN IF NOT EXISTS session_id UUID NOT NULL UNIQUE DEFAULT gen_random_uuid()`. It gives every existing user their own value.
- `src/session.py`: `User` receives `session_id` and `get_id()` returns it. The loader searches by it. `current_user.id` is still the user id, so the task queries do not change.
- SQL and queries: replace `fetch_user_by_id` with `fetch_user_by_session_id`; add `session_id` to `fetch_user_by_email.sql`; `update_password.sql` also sets `session_id = gen_random_uuid()` and returns it.
- `routes/auth.py`: pass `session_id` when creating the `User`.
- `routes/account.py`: after changing the password, call `login_user()` with the new `session_id`, so only the current device stays logged in.

Effect: everyone has to log in again once after this change is deployed.

### 5. Login timing and input (done)

- `routes/auth.py`: if the email does not exist, verify the password against a fixed dummy hash, created once at startup, and then answer "Invalid Credentials".
- New `hasInvalidChars` (Python and JavaScript): rejects `\x00` and broken Unicode characters (`\ud800`), which also caused a 500. Used by the name, description and password validators. The description has no browser validator, so the server message is enough.

Sign up still answers "The user already exists". Hiding it needs email verification (see "Out of scope"); the limit in step 3 makes it slow to abuse.

### 6. Security headers (done)

In an `after_request` in `app.py`:

- `Content-Security-Policy`: `default-src 'self'; object-src 'none'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'`. The project has no inline scripts, inline styles or external resources, so it needs no exceptions.
- `X-Content-Type-Options: nosniff`
- `Referrer-Policy: same-origin`. Do not use `no-referrer`: Flask-WTF checks the referrer over HTTPS.
- `Cache-Control: no-store`, except for `/static/`.
- `Strict-Transport-Security: max-age=31536000`, only when `HTTPS=true`.

### 7. Production server (new package: waitress, works on Windows) (done)

- `README.md`, `CLAUDE.md`: keep `python app.py` for development. For production: `waitress-serve --listen=127.0.0.1:8000 --threads=8 app:app`. Eight threads fit in the pool of 10 connections.
- HTTPS is handled by a proxy in front. Document waitress's `--trusted-proxy` options: without them every visitor has the proxy's IP and shares the same rate limit. Never trust those headers without a proxy, because the client can fake them.

### 8. Documentation (done)

- `security.md`: move what is solved to "What is in place" and leave only the remaining gaps.
- `architecture.md`: new column, startup, errors 400, 413 and 429, `jsonHeaders.js`.
- `features.md`: attempt limits, and other sessions closing on password change.
- `router.md`, `CLAUDE.md`: new files, variable and packages.

## Checks

There are no automated tests, so check by hand after each step, with a test account:

1. Startup fails without a valid `SECRET_KEY`.
2. Sign up, log in, create, edit and delete a task, change the password, delete the account and log out all still work, with no CSP errors in the console.
3. A POST without a token answers 400; a 20 KB body answers 413.
4. The sixth failed login answers 429, and another email can still log in from the same IP.
5. With two browsers logged in, changing the password in one logs out the other and not itself.
6. Login takes a similar time with an existing and a missing email.
7. A task name containing `\u0000` answers 400.
8. With `HTTPS=true`, the cookie has `Secure`.
9. Existing users and their tasks are still there after the `ALTER TABLE`.

## Out of scope

- **Email verification and password recovery**: need an email service. They are the next step if the app is opened to the public.
- **Two-factor authentication**: too much for a personal to-do list.
- **Sessions per device, or closing them all on log out**: would need a sessions table. A copied cookie stays valid after logging out, until the password changes or 7 days pass.
