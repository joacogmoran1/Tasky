import { createTask, deleteTask, getTasks, updateTask } from "../api/tasks.js";
import { closeModalLater, editingId, openModal } from "./modal.js";
import { isValidName } from "../shared/isValidName.js";
import { setFormDisabled } from "../shared/setFormDisabled.js";
import { showFormError } from "../shared/showFormError.js";
import { showFormSuccess } from "../shared/showFormSuccess.js";


const list = document.querySelector("#list");
const listEmpty = document.querySelector("#list-empty");

const modalSubmitButton = document.querySelector("#modal-submit-button");
const modal = document.querySelector("#modal");

const EDIT_ICON = `
    <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none"
        stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
        <path d="M12 20h9" />
        <path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4Z" />
    </svg>
`;

const TRASH_ICON = `
    <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none"
        stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
        <path d="M3 6h18" />
        <path d="M8 6V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2" />
        <path d="M19 6l-1 14a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2L5 6" />
        <path d="M10 11v6" />
        <path d="M14 11v6" />
    </svg>
`;

const createItem = (task) => {
    const { id, name, description, created_at } = task;

    const item = document.createElement("li");
    item.classList.add("list-item");
    item.dataset.id = id;

    const nameSpan = document.createElement("span");
    nameSpan.classList.add("list-name");
    nameSpan.textContent = name;

    const descriptionSpan = document.createElement("span");
    descriptionSpan.classList.add("list-description");
    descriptionSpan.textContent = description;

    const dateSpan = document.createElement("span");
    dateSpan.classList.add("list-date");
    dateSpan.textContent = new Date(created_at).toLocaleDateString();

    const editButton = document.createElement("button");
    editButton.type = "button";
    editButton.classList.add("list-edit-button");
    editButton.ariaLabel = "Edit task";
    editButton.innerHTML = EDIT_ICON;
    editButton.addEventListener("click", () => openModal(task));

    const deleteButton = document.createElement("button");
    deleteButton.type = "button";
    deleteButton.classList.add("list-delete-button");
    deleteButton.ariaLabel = "Delete task";
    deleteButton.innerHTML = TRASH_ICON;
    deleteButton.addEventListener("click", () => removeTask(id, item, deleteButton));

    const actions = document.createElement("div");
    actions.classList.add("list-actions");
    actions.append(editButton, deleteButton);

    item.append(nameSpan, descriptionSpan, dateSpan, actions);
    return item;
}

// Claude code gave me the idea to create a separate function to render
// the list, and how to call the delete function
const create_list = (tasks) => {
    list.querySelector(".list-header").after(...tasks.map(createItem));
}

// Creates a new task, or saves the one being edited
const submitTask = async (event) => {
    event.preventDefault();

    const form = document.querySelector("#task-modal");
    const [name, description] = form.elements;
    const sanitizedName = name.value.trim();
    const sanitizedDescription = description.value.trim();

    if (!isValidName(sanitizedName)) return showFormError("Name must be between 3 and 255 characters.", modal);

    const id = editingId;
    setFormDisabled(form, true);

    try {
        const response = id
            ? await updateTask(id, sanitizedName, sanitizedDescription)
            : await createTask(sanitizedName, sanitizedDescription);

        if (!response.state) showFormError(response.message, modal);
        else {
            if (id) {
                // The edited task keeps its place in the list
                list.querySelector(`[data-id="${id}"]`)?.replaceWith(createItem(response.data));
            } else {
                create_list([response.data]);
                name.value = "";
                description.value = "";
            }

            showFormSuccess(response.message, modal);
            closeModalLater();
        }
    } catch (error) {
        console.error(error.message);
        showFormError("Ups! Something went wrong.", modal);
    } finally {
        setFormDisabled(form, false);
    }

}

const removeTask = async (id, item, deleteButton) => {
    deleteButton.disabled = true;

    try {
        const response = await deleteTask(id);
        if (response.state) return item.remove();
        console.error(response.message);
    } catch (error) {
        console.error(error.message);
    }

    deleteButton.disabled = false;
}

const getAllTasks = async (event) => {
    event.preventDefault();

    try {
        const response = await getTasks();
        if (!response.state) return console.error(response.message);

        create_list(response.data);
        // From now on, list.css hides it while there are tasks
        listEmpty.hidden = false;
    } catch (error) {
        console.error(error.message);
    }
}

modalSubmitButton.addEventListener(
    "click", async (event) => {
        await submitTask(event);
    }
);

addEventListener(
    "DOMContentLoaded", async (event) => {
        await getAllTasks(event);
    }
);

