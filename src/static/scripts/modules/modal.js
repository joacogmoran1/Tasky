const createTaskButton = document.querySelector("#create-task-button");

const overlay = document.querySelector("#overlay");
const modal = document.querySelector("#modal");
const modalCancelButton = document.querySelector("#modal-cancel-button");

const openModal = (event) => {
    event.preventDefault();
    overlay.classList.add("overlay-active");
    modal.classList.add("modal-active");
}

export const closeModal = (event) => {
    event.preventDefault();
    overlay.classList.remove("overlay-active");
    modal.classList.remove("modal-active");
}

createTaskButton.addEventListener("click", openModal);
modalCancelButton.addEventListener("click", closeModal)