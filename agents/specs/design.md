# Design

Plain CSS, light theme only. Font: Segoe UI with system fallbacks. Icons are inline SVGs that use `currentColor`.

## Colors

Defined as variables in `src/static/styles/index.css`. Use the variables, not hex values.

| Use | Variable |
| --- | --- |
| Main buttons and links, and their hover | `--color-sky`, `--color-blue` |
| Edit icon and its hover | `--color-primary`, `--color-primary-hover` |
| Delete, log out, errors | `--color-danger`, `--color-danger-hover`, `--color-danger-bg` |
| Success | `--color-success`, `--color-success-text`, `--color-success-bg` |
| Page background | `--color-bg` |
| Cards, header, toolbar | `--color-surface` or `--color-white` |
| Side menu, list header | `--color-black` |
| Text, secondary text | `--color-text`, `--color-text-muted` |
| Borders | `--color-border` |
| Number on the 404 page | `--gradient-brand` |

## Breakpoints

The base styles are for laptops. Each file ends with its own media queries.

| Size | Query | Main changes |
| --- | --- | --- |
| Mobile | `max-width: 640px` | Side menu becomes a bottom bar, description goes below the task name, login image becomes a banner |
| Tablet and mobile | `max-width: 1024px` | Bigger touch areas (about 44px), 16px inputs so iOS does not zoom, menu label below the icon |
| Laptop | base | |
| Monitor | `min-width: 1600px` | Larger text and spacing, content up to 1600px wide |

## Layouts

- **`AppLayout.html`** (home, configuration): grid with a black side menu, a header and the content.
- **`AuthLayout.html`** (login, signup): image on one half, form on the other.
- **`404.html`** does not use a layout.

## Components

- **Header**: greeting, user name and log out button.
- **Menu**: Home and Configuration. The whole item is clickable.
- **Toolbar**: title and "create" button.
- **List**: grid with 4 equal columns (name, description, date, actions).
- **Modal**: a `<dialog>` inside `#overlay`. It is shown with the classes `modal-active` and `overlay-active`, not with `showModal()`, so it has no native Escape or focus handling.
- **Card** (`.section-card`): blocks on the configuration page, in 3, 2 or 1 columns.
- **Form message**: `.content-form-error` and `.content-form-success`.

## CSS conventions

- One file per component, layout or page. Each page links its own in the `styles` block, and `index.css` loads last.
- Class names use hyphens and start with the component: `list-item`, `modal-form-btns`.
- Common values: 10px radius for containers, 5px for inputs and most buttons, spacing of 10px or 20px.
- `home.css` and `config.css` both style the bare `section` tag, so do not load them on the same page.
- The form message styles are repeated in `modal.css`, `auth.css` and `config.css`. Change all three.
