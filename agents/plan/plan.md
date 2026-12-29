# Plan: close sessions one by one

Status: done.

## Goal

The configuration page lists the user's open sessions and lets them close any session except the current one, which is closed with log out.

## Steps

1. `db.py`: new column `sessions.device`, a short text such as "Chrome on Windows".
2. New `utils/getDevice.py`: turns the browser's `User-Agent` into that text. Only the short text is stored, not the full header or the IP.
3. SQL and queries: `create_session()` and `update_password()` receive the device. New `fetch_sessions()` and `close_session()`, both filtered by `user_id`.
4. `routes/account.py`: `GET /api/account/sessions/getall` and `DELETE /api/account/sessions/delete`.
5. Browser: "Sessions" card in `config.html`, new `modules/sessions.js`, two functions in `api/config.js`. `config.js` reloads the list after changing the password, because that closes the other sessions.
6. Docs: specs, router and README.

## Notes

- Sessions opened before this change show "Unknown device" until the next log in.
- The device is only a hint: the browser sends it and it can be faked.
- No new packages.
