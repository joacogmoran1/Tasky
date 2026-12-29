export function showFormError(message, card) {
    const errorMessage = card.querySelector(".content-form-error");
    errorMessage.classList.add("content-form-error-visible");
    errorMessage.textContent = message;

    setTimeout(() => {
        errorMessage.classList.remove("content-form-error-visible");
        errorMessage.textContent = "";
    }, 2000);
}
