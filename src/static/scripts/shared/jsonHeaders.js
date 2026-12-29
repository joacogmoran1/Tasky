// Headers for requests that send JSON. The layouts put the CSRF token in a <meta> tag,
// and the server rejects any POST, PUT or DELETE without it
export function jsonHeaders() {
    return {
        "Content-Type": "application/json",
        "X-CSRFToken": document.querySelector('meta[name="csrf-token"]').content
    };
}
