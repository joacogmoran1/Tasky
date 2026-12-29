# Security

## What is in place

| Topic | How |
| --- | --- |
| Passwords | Hashed with Argon2 (`argon2-cffi` defaults). Never stored, returned or logged as text |
| Session | Flask-Login, in a cookie signed with `SECRET_KEY`. It stores the id of a row in `sessions`, one per device, checked on each request. Logging out deletes the row, so a copied cookie stops working. Changing the password or deleting the account deletes all the rows of the user. The configuration page lists the open sessions and closes them one by one, filtering by `current_user.id`. The server rejects a session 7 days after the log in. The cookie is `HttpOnly` and `SameSite=Lax`, and is `Secure` when `HTTPS=true` |
| Access | `@login_required` on every private route |
| Task ownership | Listing, editing and deleting filter by `current_user.id`. Someone else's task answers 404, the same as one that does not exist |
| Sensitive actions | Changing the password and deleting the account ask for the current password |
| SQL injection | Values are always sent as `%s` parameters |
| XSS | Jinja escapes by default. `list.js` uses `textContent`; `innerHTML` is only for the fixed icons |
| Validation | Always repeated on the server. Task ids must be valid UUIDs. Names, descriptions and passwords cannot contain NUL or broken Unicode characters |
| Login errors | Same message and similar response time for a wrong email and a wrong password |
| Internal errors | Logged on the server. The user gets a generic message |
| Open redirect | The login always goes to `/` and ignores `next` |
| Secrets | In `.env`, ignored by Git. Only `.env.example` is committed, without secrets. The app does not start if `SECRET_KEY` has fewer than 32 characters |
| CSRF | Flask-WTF's `CSRFProtect` requires a token on every POST, PUT and DELETE. `fetch` sends it in `X-CSRFToken` (`shared/jsonHeaders.js`) and the logout form in a hidden field |
| Rate limits | See the table below. Reaching one answers 429 and logs the route and IP |
| Security headers | Added to every answer in `app.py`: Content-Security-Policy, `X-Content-Type-Options: nosniff`, `Referrer-Policy: same-origin`, `Cache-Control: no-store` (except static files) and, with `HTTPS=true`, Strict-Transport-Security for a year |
| Request size | Bodies over 16 KB answer 413 |
| Dependencies | Direct ones have pinned versions in `requirements.txt` |

### Rate limits

| Action | Limit | Counted by |
| --- | --- | --- |
| Log in | 5 failed attempts per 15 minutes | IP + email |
| Log in | 20 per minute | IP |
| Sign up | 5 per hour, counting created accounts and repeated emails | IP |
| Change password and delete account, together | 5 wrong passwords per 15 minutes | user |
| Create, edit and delete tasks, together | 60 per minute | user |

Defined with Flask-Limiter in `src/limiter.py` and `routes/auth.py`. The counters live in memory, so they reset on restart and are not shared between processes: running more than one needs a shared storage such as Redis. Behind a proxy, the app needs waitress's `--trusted-proxy` options to receive the real IP of the visitor. On Render, `--trusted-proxy-count` must match the number of proxies: with a wrong one, visitors share a limit or can fake their IP. Without a proxy they must not be used, because anyone could fake their IP.

## Rules for changes

- The 7 days of a session are written in four places: `fetch_user_by_session_id.sql`, `fetch_sessions.sql`, `delete_expired_sessions.sql` and `PERMANENT_SESSION_LIFETIME` in `app.py`. Change them together.
- Take the user id from `current_user`, never from the request.
- Put the ownership filter in the SQL (`AND user_id = %s`), not in a later check in Python.
- `sessions.device` comes from a header that the browser can fake. Use it only to show it.
- The session ids sent to the page are useless without the signature made with `SECRET_KEY`. Do not accept them as a log in anywhere else.
- Never return or log the password hash. `fetch_user_by_session_id` leaves it out; `fetch_email` includes it.
- Do not use `|safe` in Jinja, or `innerHTML` with user data.
- The Content-Security-Policy only allows files of this site. Do not add inline scripts, `onclick` or `style` attributes, or files from other sites: the browser blocks them.
- Do not change the referrer policy to `no-referrer`: Flask-WTF would reject every POST over HTTPS.
- Read JSON with `get_json(silent=True)` and do not add `force=True`: requiring the JSON content type is a second barrier against CSRF.
- Send every new `fetch` that changes data with `jsonHeaders()`, and add the hidden `csrf_token` field to plain forms. Do not use `@csrf.exempt`.

## Known gaps

Found by reading the code, not by a security audit. Review them before publishing the app.

- **Password guessing from many IPs is not stopped**, because the login limits count by IP.
- **It is possible to find out which emails have an account.** Signup answers "The user already exists". Hiding it needs email verification; the sign up limit makes it slow to abuse.
- **Emails are not verified.**
- **HTTPS depends on the deployment.** The app does not provide it: it needs a proxy in front and `HTTPS=true` (see "In production" in `README.md`). `python app.py` is only for development.
