# Plan: publish two versions on Render

Status: files ready, not published.

## Goal

Show two versions of the project, each with its own URL, database and `SECRET_KEY`: `v1` (v1.0 with responsive design, from `86f723c`) and `main` (the version made with agents).

## Steps

1. Done. Branch `v1`: pin `requirements.txt`, add waitress, secure the cookie (`app.py`, `.env.example`), document Render (`README.md`).
2. Done. `main`: document Render in `README.md`, `architecture.md` and `security.md`.
3. Push both branches.
4. Create the databases and the two web services on Render.
5. Test both URLs, and check `--trusted-proxy-count` on `main`.
