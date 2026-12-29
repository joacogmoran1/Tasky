# Design

Simple, modern and professional: one rounded white panel on a soft gray background, thin lines, one accent color. Shadows only on the current menu item and the modal. Plain CSS, light theme only. Font: Segoe UI with system fallbacks. Icons are inline SVGs that use `currentColor`.

## Colors

Defined as variables in `src/static/styles/index.css`. Use the variables, not hex values.

| Use | Variable |
| --- | --- |
| Main buttons, links, focus, icon of the current page in the menu | `--color-primary`, `--color-primary-hover`, `--color-primary-bg` |
| Text on a main button | `--color-on-primary` |
| Delete, errors | `--color-danger`, `--color-danger-hover`, `--color-danger-bg` |
| Success | `--color-success-text`, `--color-success-bg` |
| Panel, inputs, modal, current menu item | `--color-surface` |
| Background, side menu, list header, row under the mouse | `--color-bg` |
| Hover of quiet items | `--color-hover` |
| Text, secondary text and icons | `--color-text`, `--color-text-muted` |
| Lines, input borders | `--color-border`, `--color-border-input` |
| Behind the modal | `--color-overlay` |

Use the primary color only for the main action and the current page. Red appears only on delete account, errors and the hover of the delete icon.

## Breakpoints

The base styles are for laptops. Each file ends with its own media queries.

| Size | Query | Main changes |
| --- | --- | --- |
| Mobile | `max-width: 640px` | No panel, side menu becomes a white bottom bar, log out moves to the configuration page, each task is one column next to its buttons, buttons use the full width (except in the header), the login image is hidden |
| Tablet and mobile | `max-width: 1024px` | Bigger touch areas (about 44px), 16px inputs so iOS does not zoom, menu label below the icon |
| Laptop | base | |
| Monitor | `min-width: 1600px` | Only in `index.css`: the root font is 18px and everything grows, because sizes are in `rem` |

## Layouts

- **`AppLayout.html`** (home, configuration): grid with a side menu, a header and the content. The header and the content look like one panel. Each page fills the `header` block and puts its content in `.page`. Both use the full width next to the menu.
- **`AuthLayout.html`** (login, signup): rounded image on one half, form on the other. The logo and the title share a row.
- **`404.html`** does not use a layout.

## Components

- **Buttons, inputs and messages** (`form.css`, loaded on every page): `.button`, with `.button-secondary` or `.button-danger`; `.form`, `.field` (label) and `.input`; `.content-form-error` and `.content-form-success`.
- **Header**: `h1.header-title` on the left and the main action of the page, if any, on the right ("New task" on the home page).
- **Menu**: logo, Home and Configuration. At the bottom, under a line, the log out button. On mobile that button is hidden and the configuration page shows its own (`.setting-logout`). `aria-current="page"` marks the current page.
- **List**: grid with name, description, date and actions. `#list-empty` appears when there are no tasks.
- **Modal**: a `<dialog>` inside `#overlay`. It is shown with the classes `modal-active` and `overlay-active`, not with `showModal()`, so it has no native Escape or focus handling.
- **Setting** (`.setting`): rows on the configuration page, with the explanation on the left and `.setting-content` on the right.
- **Logo**: `assets/logo.svg`.

## CSS conventions

- One file per component, layout or page. Each page links its own in the `styles` block. `form.css` loads first, so the others can adjust it, and `index.css` loads last.
- Class names use hyphens and start with the component: `list-item`, `modal-form-btns`.
- Sizes are in `rem`, except lines and touch areas. Radius: `--radius`, or `--radius-panel` for the panel, the modal and the login image.
- Colors change with a short transition, set once in `index.css`. Animations and transitions are off when the user prefers reduced motion.
