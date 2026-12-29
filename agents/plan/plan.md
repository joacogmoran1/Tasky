# Plan: one session per device

Status: done.

## Goal

Each log in gets its own session, stored in the database. Logging out ends that session on the server, so a copied cookie stops working, without affecting the user's other devices.

Today all the devices of a user share `users.session_id`, and logging out only deletes the cookie of that browser.

## Behavior

| Action | Sessions closed |
| --- | --- |
| Log in | The previous one of that browser, if any |
| Log out | Only the current one |
| Change password | All. The current device gets a new one |
| Delete account | All |
| 7 days after logging in | That one, checked by the server |

## Steps

1. `db.py`: new table `sessions` (`id` UUID, `user_id` → `users.id`, `created_at`). Stop adding `users.session_id`.
2. SQL: new `create_session.sql`, `delete_session.sql`, `delete_user_sessions.sql` and `delete_expired_sessions.sql`. `fetch_user_by_session_id.sql` joins `sessions` and ignores the expired ones. `fetch_user_by_email.sql` and `update_password.sql` no longer use `session_id`.
3. New `queries/sessions.py`: `create_session()`, which also deletes the expired sessions, and `delete_session()`.
4. `queries/account.py`: `update_password()` replaces all the sessions with a new one, and `delete_user()` deletes them. Each in one transaction.
5. `routes/auth.py`: log in creates the session and log out deletes it.
6. Docs: `architecture.md`, `security.md`, `features.md`, `router.md`.

## Notes

- Everyone has to log in again once.
- Databases that already have `users.session_id` keep the column, unused. Removing it is optional: `ALTER TABLE users DROP COLUMN session_id`.
- No new packages.

## Out of scope

- A page that lists the open sessions and lets the user close them one by one.
