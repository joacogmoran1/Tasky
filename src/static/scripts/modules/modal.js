const createTaskButton = document.querySelector("#create-task-button");

const overlay = document.querySelector("#overlay");
const modal = document.querySelector("#modal");
const modalTitle = document.querySelector("#modal-title");
const modalCancelButton = document.querySelector("#modal-cancel-button");

const form = document.querySelector("#task-modal");
const modalSubmitButton = document.querySelector("#modal-submit-button");

// Id of the task being edited, or null when creating a new one
export let editingId = null;
let closeTimer = null;

// Without a task the modal creates a new one; with a task it edits it
export const openModal = (task = null) => {
    // A previous save may still be waiting to close the modal
    clearTimeout(closeTimer);

    const [name, description] = form.elements;
    name.value = task ? task.name : "";
    description.value = task ? task.description : "";

    editingId = task ? task.id : null;
    modalTitle.textContent = task ? "Edit task" : "New task";
    modalSubmitButton.textContent = task ? "Save" : "Create";

    overlay.classList.add("overlay-active");
    modal.classList.add("modal-active");
}

const closeModal = () => {
    overlay.classList.remove("overlay-active");
    modal.classList.remove("modal-active");
}

// Leaves time to read the success message before closing
export const closeModalLater = () => {
    closeTimer = setTimeout(closeModal, 1500);
}

createTaskButton.addEventListener("click", () => openModal());
modalCancelButton.addEventListener("click", (event) => {
    event.preventDefault();
    closeModal();
});
