# Security

## What is in place

| Topic | How |
| --- | --- |
| Passwords | Hashed with Argon2 (`argon2-cffi` defaults). Never stored, returned or logged as text |
| Session | Flask-Login, in a cookie signed with `SECRET_KEY`. The user is loaded from the database on each request, so a deleted account loses access at once |
| Access | `@login_required` on every private route |
| Task ownership | Listing, editing and deleting filter by `current_user.id`. Someone else's task answers 404, the same as one that does not exist |
| Sensitive actions | Changing the password and deleting the account ask for the current password |
| SQL injection | Values are always sent as `%s` parameters |
| XSS | Jinja escapes by default. `list.js` uses `textContent`; `innerHTML` is only for the fixed icons |
| Validation | Always repeated on the server. Task ids must be valid UUIDs |
| Login errors | Same message for a wrong email and a wrong password |
| Internal errors | Logged on the server. The user gets a generic message |
| Open redirect | The login always goes to `/` and ignores `next` |
| Secrets | In `.env`, ignored by Git. Only `.env.example` is committed, without values |

## Rules for changes

- Take the user id from `current_user`, never from the request.
- Put the ownership filter in the SQL (`AND user_id = %s`), not in a later check in Python.
- Never return or log the password hash. `fetch_user_by_id` leaves it out; `fetch_email` includes it.
- Do not use `|safe` in Jinja, or `innerHTML` with user data.
- Read JSON with `get_json(silent=True)` and do not add `force=True`: requiring the JSON content type is part of the CSRF protection (see below).

## Known gaps

Found by reading the code, not by a security audit. Review them before publishing the app.

- **No CSRF tokens.** The JSON endpoints are partly protected, because another site cannot send JSON without a CORS preflight, and the app does not allow it. `/logout` is a plain form, so another site could try to log the user out.
- **Session cookie with Flask's defaults.** It is `HttpOnly`, but `SESSION_COOKIE_SECURE` and `SESSION_COOKIE_SAMESITE` are not set. HTTPS needs the first one.
- **No limit on login attempts**, or on sign ups.
- **It is possible to find out which emails have an account.** Signup answers "The user already exists", and login answers faster when the email does not exist, because it skips the hash check.
- **Changing the password does not close other sessions.**
- **Emails are not verified.**
- **No security headers**, such as Content-Security-Policy.
- **Dependencies have no pinned versions** in `requirements.txt`.
- **`python app.py` uses Flask's development server**, which is not meant for production.
