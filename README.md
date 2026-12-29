# Tasky

#### Video Demo: https://youtu.be/0KUc4UUQOyA

#### Description:

Tasky is a web application for keeping a personal to-do list. Each person creates an account, logs in and manages their own tasks, which nobody else can see. It is built with Flask and PostgreSQL on the server, and with HTML, CSS and plain JavaScript in the browser.

This is my final project for CS50x.

## Features

- Sign up, log in and log out.
- Create a task with a name and an optional description.
- See all your tasks, newest first, with their description and the date they were created.
- Edit the name and description of a task.
- Delete a task.
- Change your password, after confirming the current one.
- See the devices where your account is open and close them one by one.
- Delete your account and all its tasks, after confirming your password.
- A custom page for addresses that do not exist (404).

## How to run it

You need Python 3 and a PostgreSQL database (version 13 or later).

1. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   .venv\Scripts\activate        # Windows
   source .venv/bin/activate     # macOS and Linux
   ```

2. Install the dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Copy `.env.example` to a new file called `.env` and fill it in:

   | Variable | Value |
   | --- | --- |
   | `DB_HOST` | Address of the database server |
   | `DB_PORT` | Port of the database server, usually `5432` |
   | `DB_NAME` | Name of an existing, empty database |
   | `DB_USER` | Database user |
   | `DB_PWD` | Password of that user |
   | `SECRET_KEY` | A random text of at least 32 characters, used by Flask to sign the session cookie. The app does not start without it |
   | `HTTPS` | `true` if the site is served over HTTPS, so the session cookie is never sent without it. `false` to run it locally. With `true`, browsers also remember for a year to use only HTTPS with the site |

   You can generate a secret key with `python -c "import secrets; print(secrets.token_hex(32))"`.

4. Start the application:

   ```bash
   python app.py
   ```

5. Open <http://127.0.0.1:5000>. The tables are created automatically the first time.

### In production

`python app.py` uses Flask's development server. To publish the app, use waitress behind a proxy that handles HTTPS and set `HTTPS=true`.

#### On your own server

With a proxy such as Caddy or nginx:

```bash
waitress-serve --listen=127.0.0.1:8000 --threads=8 --trusted-proxy=127.0.0.1 --trusted-proxy-headers="x-forwarded-for x-forwarded-proto x-forwarded-host" app:app
```

- The proxy must run on the same machine, forward the requests to `127.0.0.1:8000` and send those three headers. They tell the app the real IP of each visitor, which the rate limits need, and that the visitor uses HTTPS.
- Without a proxy, leave out the two `--trusted-proxy` options. Otherwise, anyone could fake their IP and avoid the rate limits.
- Run a single process: the rate limits are kept in its memory. Keep the threads under 10, the size of the database connection pool.

#### On Render

1. Create a PostgreSQL server and, inside it, a database called `tasky_agents`. Each published version of Tasky needs its own database.
2. Create a Python web service from this repository, on the `main` branch, with a single instance:
   - Build command: `pip install -r requirements.txt`
   - Start command:

     ```bash
     waitress-serve --listen=0.0.0.0:$PORT --threads=8 --trusted-proxy='*' --trusted-proxy-count=1 --trusted-proxy-headers="x-forwarded-for x-forwarded-proto" app:app
     ```

3. Set the environment variables of the table above, with `HTTPS=true` and a new `SECRET_KEY`, plus `PYTHON_VERSION=3.15.2`. Do not set `PORT`: Render does it.

Here the proxy is on another machine, so waitress trusts any address (`*`). This is only safe where visitors cannot reach the app without going through the proxy.

`--trusted-proxy-count` is the number of proxies that add an address to `X-Forwarded-For`. Check it after publishing: fail the login 6 times with the same email and look for "Rate limit reached" in the logs, which must show your public IP. If it shows another one, the number is wrong and the rate limits do not work well.

## What each file does

### Server

- `app.py` is the entry point. It loads the environment variables, creates the Flask application, prepares the database, registers the routes, and defines the home page and the 404 handler.
- `src/session.py` configures Flask-Login: it defines the `User` class, loads the logged-in user on each request, and decides what happens when there is no session. Pages redirect to the login, while the API answers with a JSON error.
- `src/limiter.py` defines the limits on repeated requests, such as failed logins.
- `src/routes/` contains the routes, grouped by topic:
  - `auth.py`: sign up, log in and log out.
  - `account.py`: the configuration page, password change, open sessions and account deletion.
  - `tasks.py`: listing, creating, editing and deleting tasks.
- `src/database/db.py` opens the connection pool and creates the tables.
- `src/database/queries/` contains the Python functions that run the queries.
- `src/database/sql/` contains most of the queries, one per `.sql` file, and `load_sql.py`, which reads them.
- `src/utils/` contains the functions that validate names, descriptions, emails and passwords.

### Browser

- `src/templates/` contains the Jinja templates. `AuthLayout.html` is the base for login and signup, and `AppLayout.html` is the base for the pages behind the login. `components/` has the reusable parts (menu, list and modal), and `pages/` has one file per page.
- `src/static/scripts/api/` contains the functions that send requests to the server.
- `src/static/scripts/modules/` contains the behavior of each page: forms, the task list and the modal.
- `src/static/scripts/shared/` contains helpers used in several places, such as validating a field or showing an error in a form.
- `src/static/styles/` contains the CSS, divided into layouts, components and pages. The colors are defined once, as variables, in `index.css`.
- `src/static/assets/` contains the images.

## Database

There are two tables:

- `users`: `id`, `name`, `mail` (unique) and `password`, which stores a hash.
- `tasks`: `id`, `user_id`, `name`, `description` and `created_at`. The `user_id` column is a foreign key to `users`.

## Design decisions

**PostgreSQL and UUIDs.** I used PostgreSQL instead of SQLite, so the application works with a separate database server. The identifiers are UUIDs instead of consecutive numbers, so an id does not reveal how many users or tasks exist, and it cannot be guessed by counting.

**A connection pool.** Opening a database connection is slow. The application keeps some connections open and reuses them, up to a maximum of ten. The same helper that lends a connection also commits the changes if everything went well, or undoes them if there was an error. Thanks to this, deleting an account removes the tasks and the user together, or removes nothing.

**SQL in its own files.** Keeping most queries in `.sql` files separates them from the Python code and makes them easier to read. All values are sent as parameters, never joined into the text of the query, to prevent SQL injection.

**Passwords.** Passwords are never stored as text. They are hashed with Argon2, an algorithm designed for passwords. The login shows the same message whether the email or the password is wrong, so the message does not reveal which emails have an account.

**Each user only reaches their own tasks.** The queries for listing, editing and deleting tasks filter by the id of the logged-in user, which comes from the session and not from the browser. Knowing the id of someone else's task is not enough to edit or delete it.

**Validation on both sides.** Several forms check the data in the browser to answer quickly, but the server always checks it again, because browser checks can be skipped. Only Gmail and Outlook addresses are accepted.

**JavaScript without a framework.** The pages are rendered by Flask, and the forms and the task list use `fetch` to talk to the server without reloading the page. For a project of this size, plain JavaScript modules were enough. Task names and descriptions are inserted with `textContent`, so any HTML written in them is displayed as text and is not executed.

## Possible improvements

- Mark tasks as completed.
- Add due dates and filters.
- Adapt the design to small screens.

## Use of AI

I used Claude Code and Gemini, as a helper in this project. It suggested parts of the code, such as reading and cleaning the data sent by the forms and building the task list items, and it helped me find bugs, style the 404 page and write this README. Some of these places are also marked with comments in the code.
