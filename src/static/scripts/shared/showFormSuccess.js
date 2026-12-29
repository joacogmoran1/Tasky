export function showFormSuccess(message, card) {
    const successMessage = card.querySelector(".content-form-success");
    successMessage.classList.add("content-form-success-visible");
    successMessage.textContent = message;

    setTimeout(() => {
        successMessage.classList.remove("content-form-success-visible");
        successMessage.textContent = "";
    }, 2000);
}
