// Blocks or unblocks all the inputs and buttons of a form while a request is in progress
export function setFormDisabled(form, disabled) {
    for (const element of form.elements) {
        element.disabled = disabled;
    }
}
