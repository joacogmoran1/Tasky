# Router

Where to find each thing. Read only the row you need. Paths are relative to the repository root.

## Specs

| Question | Read |
| --- | --- |
| What does the app do? What are the rules, messages and limits of each feature? | `agents/specs/features.md` |
| How do the parts connect? Endpoints, database, frontend modules, steps to add something | `agents/specs/architecture.md` |
| How does it look? Colors, layouts, breakpoints, components | `agents/specs/design.md` |
| How are sessions, passwords, permissions and input handled? What is not covered? | `agents/specs/security.md` |

The plan for the current work is in `agents/plan/plan.md`. The rules for working on the project are in `agents/rules/`: `dependencies.md` (never install anything without asking).

## Code by task

JavaScript paths start at `src/static/scripts/`, CSS paths at `src/static/styles/` and templates at `src/templates/`.

| To change | Server | Browser |
| --- | --- | --- |
| Sign up | `src/routes/auth.py` | `modules/signup.js`, `api/auth.js`, `pages/signup.html`, `pages/auth.css` |
| Log in | `src/routes/auth.py`, `src/database/queries/auth.py` | `modules/login.js`, `api/auth.js`, `pages/login.html`, `pages/auth.css` |
| Log out | `src/routes/auth.py` | `components/menu.html`, `pages/config.html` for mobile (plain forms, no JavaScript) |
| Task list, edit and delete buttons | `src/routes/tasks.py`, `src/database/queries/tasks.py` | `modules/list.js`, `api/tasks.js`, `components/list.html`, `components/list.css`, `pages/home.html` |
| Create and edit form | `src/routes/tasks.py`, `src/database/queries/tasks.py` | `modules/modal.js` (open and close), `modules/list.js` (submit), `components/modal.html`, `components/modal.css` |
| Change password, delete account | `src/routes/account.py`, `src/database/queries/account.py` | `modules/config.js`, `api/config.js`, `pages/config.html`, `pages/config.css` |
| List and close sessions | `src/routes/account.py`, `src/database/queries/sessions.py`, `src/utils/getDevice.py` | `modules/sessions.js`, `api/config.js`, `pages/config.html`, `pages/config.css` |
| Session, expired login | `src/session.py`, `src/database/queries/sessions.py` | |
| Validation rules | `src/utils/` | `shared/isValid*.js` |
| Error and success messages in forms | | `shared/showFormError.js`, `shared/showFormSuccess.js`, `components/form.css` |
| Buttons and inputs | | `components/form.css` |
| Rate limits | `src/limiter.py`, `src/routes/`, `app.py` (429 answer) | |
| Security headers | `app.py` | |
| CSRF token | `app.py` | `shared/jsonHeaders.js`, `AppLayout.html`, `AuthLayout.html`, `components/menu.html`, `pages/config.html` |
| Tables, connections | `src/database/db.py` | |
| A SQL query | `src/database/sql/` | |
| Header, side menu | | `components/header.css`, `components/menu.*`, `AppLayout.html` |
| Colors, global styles | | `index.css` |
| 404 page | `app.py` | `pages/404.html`, `pages/404.css` |

Installation steps and the reasons behind the design decisions are in `README.md`.
