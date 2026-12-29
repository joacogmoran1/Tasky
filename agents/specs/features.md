# Features

What the app does today, seen from the user. Endpoints are in `architecture.md`.

## Limits

All text is stripped before it is checked, passwords included. NUL and broken Unicode characters are not accepted.

| Field | Rule |
| --- | --- |
| Name (user or task) | 3 to 255 characters |
| Description | Optional, up to 255 characters |
| Email | Only `@gmail.com` or `@outlook.com`, up to 255 characters, saved in lowercase |
| Password | 8 to 255 characters |

## Account

Each device has its own session, which lasts 7 days from the log in.

- **Sign up** (`/signup`): name, email and password. Shows a success message and clears the form. It does not log the user in or redirect. A repeated email answers "The user already exists".
- **Log in** (`/login`): goes to `/` on success. A wrong email and a wrong password show the same "Invalid Credentials".
- **Log out**: button at the bottom of the menu, or in the configuration page on mobile. Goes to `/login`. Other devices stay logged in.
- **Configuration** (`/config`): shows the email, which cannot be edited, and:
  - **Change password**: asks for the current and the new one. The session stays open on this device and closes on the others.
  - **Sessions**: lists the devices where the account is open, newest first, with the browser, the system and the log in date. "Close" ends that session at once, without asking. The current one says "This device" and is closed with log out.
  - **Delete account**: asks for the password, deletes the user and all their tasks, and goes to `/login`. It cannot be undone.

`/login` and `/signup` do not redirect users who are already logged in.

## Tasks

All on the home page (`/`), which requires a session.

- **List**: newest first, with name, description, creation date (in the browser's format) and actions. No pagination. When it is empty, a message says so.
- **Create**: "New task" button in the header, opens the modal. The new task goes to the top.
- **Edit**: pencil button, opens the same modal with the data filled in and a "Save" button. The task keeps its place. The creation date does not change.
- **Delete**: trash button. Deletes at once, without asking.

The modal closes 1.5 seconds after a successful save.

## Messages

- Too many attempts at logging in, signing up, confirming a password or saving tasks show "Too many attempts. Please try again later." The limits are in `security.md`.
- Forms show errors and successes above the form for 2 seconds.
- If loading the list or deleting a task fails, including because the session expired, the error only goes to the browser console.

## Not implemented

- Completed tasks, due dates, filters and search.
- Password recovery, email verification, and changing the name or email.
