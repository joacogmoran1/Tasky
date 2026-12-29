import { createTask, deleteTask, getTasks } from "../api/tasks.js";
import { isValidName } from "../shared/isValidName.js";
import { setFormDisabled } from "../shared/setFormDisabled.js";
import { showFormError } from "../shared/showFormError.js";
import { showFormSuccess } from "../shared/showFormSuccess.js";


const list = document.querySelector("#list");

const modalCreateButton = document.querySelector("#modal-create-button");
const overlay = document.querySelector("#overlay");
const modal = document.querySelector("#modal");

const TRASH_ICON = `
    <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none"
        stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
        <path d="M3 6h18" />
        <path d="M8 6V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2" />
        <path d="M19 6l-1 14a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2L5 6" />
        <path d="M10 11v6" />
        <path d="M14 11v6" />
    </svg>
`;

// Claude code gave me the idea to create a separate function to render
// the list, and how to call the delete function
const create_list = (tasks) => {
    const items = [];

    for (const { id, name, description, created_at } of tasks) {
        const item = document.createElement("li");
        item.classList.add("list-item");
        item.dataset.id = id;

        const nameSpan = document.createElement("span");
        nameSpan.textContent = name;

        const descriptionSpan = document.createElement("span");
        descriptionSpan.textContent = description;

        const dateSpan = document.createElement("span");
        dateSpan.textContent = new Date(created_at).toLocaleDateString();

        const deleteButton = document.createElement("button");
        deleteButton.type = "button";
        deleteButton.classList.add("list-delete-button");
        deleteButton.innerHTML = TRASH_ICON;
        deleteButton.addEventListener("click", () => removeTask(id, item, deleteButton));

        item.append(nameSpan, descriptionSpan, dateSpan, deleteButton);
        items.push(item);
    }

    list.querySelector(".list-header").after(...items);
}

const createNewTask = async (event) => {
    event.preventDefault();

    const form = document.querySelector("#task-modal");
    const [name, description] = form.elements;
    const sanitizedName = name.value.trim();
    const sanitizedDescription = description.value.trim();

    if (!isValidName(sanitizedName)) return showFormError("Name must be between 3 and 255 characters.", modal);

    setFormDisabled(form, true);

    try {
        const response = await createTask(sanitizedName, sanitizedDescription);
        if (!response.state) showFormError(response.message, modal);
        else {
            create_list([response.data]);
            showFormSuccess(response.message, modal);
            name.value = "";
            description.value = "";

            setTimeout(() => {
                overlay.classList.remove("overlay-active");
                modal.classList.remove("modal-active");
            }, 1500);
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
    } catch (error) {
        console.error(error.message);
    }
}

modalCreateButton.addEventListener(
    "click", async (event) => {
        await createNewTask(event);
    }
);

addEventListener(
    "DOMContentLoaded", async (event) => {
        await getAllTasks(event);
    }
);

